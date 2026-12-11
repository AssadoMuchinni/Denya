"""Rebuild Real-ESRGAN 'realesr-general-x4v3' (SRVGGNetCompact) as an ONNX model
from the official .pth weights, without PyTorch, then upscale an image in tiles."""
import zipfile, pickle, sys, numpy as np
import onnx, onnx.helper as h, onnx.numpy_helper as nh, onnxruntime as ort, cv2

def load_pth(path):
    z = zipfile.ZipFile(path); root = z.namelist()[0].split('/')[0]
    class Storage:
        def __init__(self, key, dtype): self.key, self.dtype = key, dtype
    class U(pickle.Unpickler):
        def find_class(self, mod, name):
            if name == '_rebuild_tensor_v2':
                def rb(st, off, size, stride, *a):
                    buf = np.frombuffer(z.read(f'{root}/data/{st.key}'), dtype=st.dtype)
                    n = int(np.prod(size)) if size else 1
                    return np.lib.stride_tricks.as_strided(buf[off:], shape=size, strides=[s*buf.itemsize for s in stride]).copy() if size else buf[off:off+1].reshape(())
                return rb
            if name == 'OrderedDict':
                import collections; return collections.OrderedDict
            if name in ('FloatStorage',): return np.float32
            if name in ('HalfStorage',): return np.float16
            return super().find_class(mod, name)
        def persistent_load(self, pid):
            _, storage_type, key, loc, numel = pid
            dt = storage_type if isinstance(storage_type, type) else np.float32
            return Storage(key, dt)
    d = U(z.open(f'{root}/data.pkl')).load()
    return d.get('params_ema') or d.get('params') or d

W = load_pth(sys.argv[1])
keys = sorted({k.rsplit('.',1)[0] for k in W}, key=lambda s: int(s.split('.')[1]))
nodes, inits = [], []; cur = 'x'
for i, k in enumerate(keys):
    if f'{k}.bias' in W:   # conv
        inits += [nh.from_array(W[f'{k}.weight'].astype(np.float32), f'{k}_w'), nh.from_array(W[f'{k}.bias'].astype(np.float32), f'{k}_b')]
        nodes.append(h.make_node('Conv', [cur, f'{k}_w', f'{k}_b'], [f'{k}_o'], pads=[1,1,1,1])); cur = f'{k}_o'
    else:                  # PReLU (one slope per channel)
        inits.append(nh.from_array(W[f'{k}.weight'].astype(np.float32).reshape(-1,1,1), f'{k}_s'))
        nodes.append(h.make_node('PRelu', [cur, f'{k}_s'], [f'{k}_o'])); cur = f'{k}_o'
nodes.append(h.make_node('DepthToSpace', [cur], ['ps'], blocksize=4, mode='CRD'))
inits.append(nh.from_array(np.array([1,1,4,4], np.float32), 'scales'))
nodes.append(h.make_node('Resize', ['x', '', 'scales'], ['up'], mode='nearest'))
nodes.append(h.make_node('Add', ['ps', 'up'], ['y']))
g = h.make_graph(nodes, 'srvgg', [h.make_tensor_value_info('x', onnx.TensorProto.FLOAT, [1,3,None,None])],
                 [h.make_tensor_value_info('y', onnx.TensorProto.FLOAT, [1,3,None,None])], inits)
m = h.make_model(g, opset_imports=[h.make_opsetid('', 17)]); m.ir_version = 9; onnx.checker.check_model(m)
so = ort.SessionOptions(); so.intra_op_num_threads = 2
sess = ort.InferenceSession(m.SerializeToString(), so)
print('layers', len(keys), 'model ok')

img = cv2.imread(sys.argv[2], cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255.0   # BGR->RGB
H, Wd = img.shape[:2]; S = 4; T = 192; O = 12
out = np.zeros((H*S, Wd*S, 3), np.float32); wsum = np.zeros((H*S, Wd*S, 1), np.float32)
for y in range(0, H, T):
    for x in range(0, Wd, T):
        y0, x0, y1, x1 = max(0,y-O), max(0,x-O), min(H,y+T+O), min(Wd,x+T+O)
        t = img[y0:y1, x0:x1].transpose(2,0,1)[None]
        r = sess.run(None, {'x': t})[0][0].transpose(1,2,0)
        hh, ww = r.shape[:2]
        wy = np.minimum(np.arange(hh)+1, np.arange(hh)[::-1]+1).astype(np.float32)
        wx = np.minimum(np.arange(ww)+1, np.arange(ww)[::-1]+1).astype(np.float32)
        m_ = np.minimum(np.outer(wy, wx), 2*O*S)[..., None]
        out[y0*S:y1*S, x0*S:x1*S] += r*m_; wsum[y0*S:y1*S, x0*S:x1*S] += m_
out = (out/np.maximum(wsum,1e-6)).clip(0,1)
cv2.imwrite(sys.argv[3], (out[:, :, ::-1]*255+0.5).astype(np.uint8))
print('saved', out.shape)
