"""Studio-style polaroids: pure white wall, neutral (not yellow) skin, consistent across the set."""
import io, numpy as np, cv2
from PIL import Image, ImageOps, ImageCms
U='/mnt/user-data/uploads/'
SRC=[('01','2ce13413'),('02','f64fdd87'),('03','af88fc45'),('04','713e5aef')]
srgb=ImageCms.createProfile('sRGB')
def load(k):
    im=Image.open(U+k+'-image.jpg'); icc=im.info.get('icc_profile')
    im=ImageOps.exif_transpose(im).convert('RGB')
    if icc: im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(io.BytesIO(icc)),srgb,renderingIntent=0,outputMode='RGB')
    return np.asarray(im).astype(np.float32)/255
lin=lambda c: np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
enc=lambda c: np.where(c<=0.0031308,c*12.92,1.055*np.power(np.clip(c,0,None),1/2.4)-0.055)
def wall_seed(a):
    h,w,_=a.shape; hsv=cv2.cvtColor((a*255).astype(np.uint8),cv2.COLOR_RGB2HSV)
    m=(hsv[...,1]<45)&(hsv[...,2]>130)
    e=np.zeros((h,w),bool); bw=int(w*.14); e[:,:bw]=1; e[:,-bw:]=1; e[:int(h*.10),:]=1
    return m&e
def background(a):
    """wall = pale, low-colour pixels connected to the top/left/right edges (never the person)"""
    u8=(a*255).astype(np.uint8); hsv=cv2.cvtColor(u8,cv2.COLOR_RGB2HSV)
    cand=((hsv[...,1]<40)&(hsv[...,2]>150)).astype(np.uint8)
    cand=cv2.morphologyEx(cand,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab=cv2.connectedComponents(cand,connectivity=4)
    h,w=cand.shape; edge=set(np.unique(np.r_[lab[0],lab[:,0],lab[:,-1]]))-{0}
    m=np.isin(lab,list(edge)).astype(np.float32)
    m=cv2.erode(m,np.ones((5,5),np.uint8))                       # stay off the body outline
    return cv2.GaussianBlur(m,(0,0),3)
for n,k in SRC:
    a=load(k); L=lin(a); seed=wall_seed(a)
    wall=np.median(L[seed],axis=0); L=L*(wall.mean()/wall)          # 1) neutral white balance from the wall
    L=L*(lin(np.array(0.90))/np.median(L[seed].mean(1)))             # 2) same exposure on all four
    out=enc(np.clip(L,0,1))
    # 3) skin: take out the yellow (Lab b*) while keeping its natural warmth (a*)
    lab=cv2.cvtColor(out.astype(np.float32),cv2.COLOR_RGB2Lab)
    warm=np.clip(lab[...,2]/20,0,1)                                  # only warm/yellow pixels
    lab[...,2]-= lab[...,2]*0.22*warm
    lab[...,1]*= 0.97
    out=np.clip(cv2.cvtColor(lab,cv2.COLOR_Lab2RGB),0,1)
    # 4) studio wall: lift the background to clean white (~250)
    bg=background((out*255).astype(np.uint8)/255.0)[...,None]
    white=np.array([0.985,0.985,0.985],np.float32)
    out=out*(1-bg*0.92)+white*bg*0.92
    # 5) a little punch: soft contrast + light sharpening
    out=out+0.05*np.sin(np.pi*out)*(out-0.5)*2
    img=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    bl=cv2.GaussianBlur(img,(0,0),1.6); img=cv2.addWeighted(img,1.2,bl,-0.2,0)
    Image.fromarray(img).save(f'/tmp/pol/{n}_v2.png')
    hsv=cv2.cvtColor(img,cv2.COLOR_RGB2HSV)
    print(n,'wall now (R,G,B):',np.round(np.median(img[seed],axis=0)),' background share:',round(float((bg>0.5).mean()),2))
