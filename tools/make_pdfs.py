"""Builds the two downloadable PDFs from the site's own photos.

    downloads/Denya-Polaroids.pdf  - comp card (headshot + measurements) + all polaroids, measurements on every page
    downloads/Denya-Book.pdf       - cover, one book photo per page, contact page

Run from the repo folder:  python3 tools/make_pdfs.py
Fonts: static instances of Source Serif 4 / Instrument Sans in /tmp/pdf (see the chat notes).
"""
import glob, io, os
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONTS = '/tmp/pdf'
for name, f in [('SerifBlack', 'SerifBlack.ttf'), ('Serif', 'Serif.ttf'), ('Sans', 'Sans.ttf'), ('SansSemi', 'SansSemi.ttf')]:
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, f)))

W, H = 595.28, 841.89          # A4 portrait, in points (1 pt = 1/72 inch)
M = 40                          # page margin
INK, GREY, LIGHT = (0, 0, 0), (0.42, 0.42, 0.42), (0.85, 0.85, 0.85)

MEASURES = [('Height', '6\'2.5" / 189 cm'), ('Chest', '97 cm'), ('Waist', '80 cm'), ('Hips', '97 cm'),
            ('Shoe', '44 EU'), ('Eyes', 'Blue'), ('Hair', 'Brown')]
MGMT = 'Assistant: Ron  ·  ron.mangment@gmail.com  ·  +972 52 899 1966'
OWN = 'Denya: +972 54 556 0296  ·  @denyaissad  ·  assadomuchinni.github.io/Denya'


def jpeg(path, long_side=1600, q=85):
    """Photo as an in-memory JPEG at print-friendly size (keeps the PDF small)."""
    im = Image.open(path).convert('RGB')
    im.thumbnail((long_side, long_side), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True); b.seek(0)
    return ImageReader(b), im.size


def fit(size, box_w, box_h):
    w, h = size; s = min(box_w / w, box_h / h); return w * s, h * s


def spaced(c, x, y, text, font, size, track=1.2, color=INK, align='left'):
    """Small capitals with letter-spacing, like the site's labels."""
    width = sum(pdfmetrics.stringWidth(ch, font, size) for ch in text) + track * (len(text) - 1)
    if align == 'center': x -= width / 2
    if align == 'right': x -= width
    c.setFillColorRGB(*color); c.setFont(font, size)
    for ch in text:
        c.drawString(x, y, ch); x += pdfmetrics.stringWidth(ch, font, size) + track


def measures_row(c, y):
    """The 7 measurements in one row: label above, value below."""
    col = (W - 2 * M) / len(MEASURES)
    c.setStrokeColorRGB(*INK); c.setLineWidth(0.8); c.line(M, y + 30, W - M, y + 30)
    for i, (k, v) in enumerate(MEASURES):
        cx = M + col * i + col / 2
        spaced(c, cx, y + 14, k.upper(), 'SansSemi', 6.5, 1.1, GREY, 'center')
        c.setFont('Serif', 10.5); c.setFillColorRGB(*INK); c.drawCentredString(cx, y, v)
    c.setStrokeColorRGB(*LIGHT); c.line(M, y - 12, W - M, y - 12)


def contact_footer(c, y=M):
    c.setFont('Sans', 7.5); c.setFillColorRGB(*GREY)
    c.drawCentredString(W / 2, y + 11, MGMT); c.drawCentredString(W / 2, y, OWN)


def header(c, sub):
    c.setFont('SerifBlack', 30); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, H - M - 26, 'DENYA')
    spaced(c, W / 2, H - M - 44, sub, 'SansSemi', 7, 1.6, GREY, 'center')


def meta(c, title):
    c.setTitle(title); c.setAuthor('Denya'); c.setSubject('Model, Tel Aviv'); c.setCreator('assadomuchinni.github.io/Denya')


# ---------------- Polaroids ----------------
def polaroids(out):
    pols = sorted(glob.glob('images/polaroids/0*.webp'))
    c = canvas.Canvas(out, pagesize=(W, H)); meta(c, 'Denya — Polaroids & Measurements')
    # page 1: comp card — headshot large, measurements under it
    header(c, 'POLAROIDS  ·  DECEMBER 2026')
    img, size = jpeg(pols[0]); top = H - M - 64; bottom = M + 96
    w, h = fit(size, W - 2 * M - 60, top - bottom)
    c.drawImage(img, (W - w) / 2, bottom + (top - bottom - h) / 2, w, h)
    measures_row(c, M + 52); contact_footer(c)
    c.showPage()
    # next pages: all polaroids, 4 per page in a 2 × 2 grid, measurements again
    gap = 12; top = H - M - 64; bottom = M + 96
    cell_w = (W - 2 * M - gap) / 2; cell_h = (top - bottom - gap) / 2
    for start in range(0, len(pols), 4):
        header(c, 'POLAROIDS')
        for i, p in enumerate(pols[start:start + 4]):
            img, size = jpeg(p, 1400); w, h = fit(size, cell_w, cell_h)
            cx = M + (i % 2) * (cell_w + gap); cy = top - (i // 2 + 1) * cell_h - (i // 2) * gap
            c.drawImage(img, cx + (cell_w - w) / 2, cy + (cell_h - h) / 2, w, h)
        measures_row(c, M + 52); contact_footer(c)
        c.showPage()
    c.save()


# ---------------- Book ----------------
def book(out):
    photos = sorted(glob.glob('images/book/[0-9][0-9].webp'))
    c = canvas.Canvas(out, pagesize=(W, H)); meta(c, 'Denya — Book')
    # cover: hero photo full page, name bottom-left like the website
    img, size = jpeg('images/hero.webp', 1800)
    s = max(W / size[0], H / size[1]); w, h = size[0] * s, size[1] * s
    c.drawImage(img, (W - w) / 2, (H - h) / 2, w, h)
    for k in range(60):                                   # soft dark fade at the bottom so the name reads
        c.setFillColorRGB(0, 0, 0, alpha=0.012); c.rect(0, 0, W, 4.5 * (60 - k), stroke=0, fill=1)
    c.setFillAlpha(1); c.setFillColorRGB(1, 1, 1); c.setFont('SerifBlack', 64); c.drawString(M, 110, 'DENYA:')
    spaced(c, M + 2, 80, 'BOOK  ·  MODEL BASED IN TEL AVIV', 'SansSemi', 9, 1.8, (1, 1, 1))
    spaced(c, M + 2, 60, 'ASSADOMUCHINNI.GITHUB.IO/DENYA', 'Sans', 8, 1.6, (0.9, 0.9, 0.9))
    c.showPage()
    # one photo per page, as large as the page allows
    n = len(photos)
    for i, p in enumerate(photos, 1):
        img, size = jpeg(p)
        top, bottom = H - M, M + 22
        w, h = fit(size, W - 2 * M, top - bottom)
        c.drawImage(img, (W - w) / 2, bottom + (top - bottom - h) / 2, w, h)
        spaced(c, M, M, 'DENYA', 'SansSemi', 7, 1.6, GREY)
        spaced(c, W - M, M, f'{i:02d} / {n:02d}', 'Sans', 7, 1.2, GREY, 'right')
        c.showPage()
    # last page: measurements + contact
    c.setFont('SerifBlack', 40); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, H / 2 + 90, 'DENYA')
    spaced(c, W / 2, H / 2 + 66, 'FOR BOOKINGS AND CASTINGS', 'SansSemi', 8, 1.8, GREY, 'center')
    c.setFont('Serif', 12); c.setFillColorRGB(*INK)
    c.drawCentredString(W / 2, H / 2 + 30, 'Management: Ron')
    c.drawCentredString(W / 2, H / 2 + 12, 'ron.mangment@gmail.com  ·  +972 52 899 1966')
    c.drawCentredString(W / 2, H / 2 - 12, 'Denya: +972 54 556 0296')
    c.drawCentredString(W / 2, H / 2 - 30, '@denyaissad  ·  assadomuchinni.github.io/Denya')
    measures_row(c, H / 2 - 110)
    c.showPage(); c.save()


if __name__ == '__main__':
    os.makedirs('downloads', exist_ok=True)
    import sys
    if 'polaroids' in sys.argv or len(sys.argv) == 1: polaroids('downloads/Denya-Polaroids.pdf')
    if 'book' in sys.argv or len(sys.argv) == 1: book('downloads/Denya-Book.pdf')
    for f in sorted(glob.glob('downloads/*.pdf')):
        print(f, round(os.path.getsize(f) / 1e6, 2), 'MB')
