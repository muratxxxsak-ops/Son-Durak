"""Hand-drawn animal faces (24 Dec 2026). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
from PIL import Image
from formats.xmas import _new, _circ, INK, WHITE, LW

PINK = (255, 140, 160, 255)
_c = {}

def _eyes(d, y, dx, r=30, look=0, pr=15):
    for s in (-1, 1):
        _circ(d, 240 + s * dx, y, r, WHITE, 8); _circ(d, 240 + s * dx + look, y + 2, pr, INK)

def frog(odd):
    im, d = _new(); g = (92, 190, 70, 255)
    for x in (140, 340): _circ(d, x, 130, 78, g, LW)
    d.ellipse((50, 130, 430, 440), fill=g, outline=INK, width=LW)
    for x in (140, 340): _circ(d, x, 142, 66, g); _circ(d, x, 128, 44, WHITE, 8); _circ(d, x, 130, 20, INK)
    d.arc((130, 210, 350, 370), 15, 165, fill=INK, width=14)
    for x in (100, 380): _circ(d, x, 300, 26, PINK)
    if odd: d.rounded_rectangle((206, 356, 274, 446), 32, fill=(240, 50, 80, 255), outline=INK, width=9); d.line((240, 366, 240, 412), fill=(170, 20, 50, 255), width=8)
    return im

def penguin(odd):
    im, d = _new(); k = (46, 58, 92, 255); o = (255, 160, 30, 255)
    for i, x in enumerate((170, 310)):
        if not (odd and i == 1): d.ellipse((x - 58, 392, x + 58, 456), fill=o, outline=INK, width=9)
    d.ellipse((38, 210, 130, 370), fill=k, outline=INK, width=9); d.ellipse((350, 210, 442, 370), fill=k, outline=INK, width=9)
    d.rounded_rectangle((84, 28, 396, 432), 150, fill=k, outline=INK, width=LW)
    d.ellipse((112, 90, 250, 250), fill=WHITE); d.ellipse((230, 90, 368, 250), fill=WHITE); d.ellipse((124, 170, 356, 416), fill=WHITE)
    for x in (188, 292): _circ(d, x, 160, 20, INK)
    d.polygon([(204, 190), (276, 190), (240, 240)], fill=o, outline=INK, width=8)
    return im

def owl(odd):
    im, d = _new(); b = (150, 98, 60, 255); c = (240, 208, 160, 255)
    for s in (-1, 1): d.polygon([(240 + s * 60, 90), (240 + s * 176, 24), (240 + s * 172, 190)], fill=b, outline=INK, width=LW)
    d.rounded_rectangle((62, 72, 418, 446), 160, fill=b, outline=INK, width=LW); d.ellipse((136, 236, 344, 436), fill=c)
    for x, y in ((190, 316), (240, 316), (290, 316), (214, 362), (266, 362), (240, 406)):
        if not (odd and (x, y) == (240, 316)): d.arc((x - 22, y - 24, x + 22, y + 14), 10, 170, fill=b, width=13)
    for x in (164, 316): _circ(d, x, 180, 78, c, 10); _circ(d, x, 180, 44, INK); _circ(d, x + 14, 164, 13, WHITE)
    d.polygon([(212, 210), (268, 210), (240, 266)], fill=(255, 170, 40, 255), outline=INK, width=8)
    return im

def panda(odd):
    im, d = _new(); k = (50, 46, 60, 255)
    for x in (104, 376): _circ(d, x, 104, 70, k, 9)
    d.ellipse((40, 60, 440, 440), fill=WHITE, outline=INK, width=LW)
    for s in (-1, 1): d.ellipse((240 + s * 92 - 58, 170, 240 + s * 92 + 58, 306), fill=k)
    for s in (-1, 1): _circ(d, 240 + s * 86, 236, 25, WHITE); _circ(d, 240 + s * 86 + (-9 if odd else 9), 236, 14, INK)
    d.ellipse((208, 286, 272, 330), fill=INK)
    d.arc((178, 310, 242, 372), 10, 140, fill=INK, width=11); d.arc((238, 310, 302, 372), 40, 170, fill=INK, width=11)
    return im

def cat(odd):
    im, d = _new(); o = (250, 160, 60, 255); s2 = (205, 112, 28, 255)
    for s in (-1, 1):
        d.polygon([(240 + s * 40, 120), (240 + s * 178, 22), (240 + s * 190, 230)], fill=o, outline=INK, width=LW)
        d.polygon([(240 + s * 104, 112), (240 + s * 156, 72), (240 + s * 162, 160)], fill=PINK)
    d.ellipse((42, 92, 438, 440), fill=o, outline=INK, width=LW)
    for x, h in ((192, 158), (240, 176), (288, 158)): d.line((x, 112, x, h), fill=s2, width=22)
    for x in (156, 324): _circ(d, x, 236, 36, (190, 240, 130, 255), 8); d.ellipse((x - 11, 208, x + 11, 264), fill=INK)
    d.polygon([(214, 288), (266, 288), (240, 318)], fill=PINK, outline=INK, width=7)
    d.arc((180, 296, 242, 360), 10, 140, fill=INK, width=11); d.arc((238, 296, 300, 360), 40, 170, fill=INK, width=11)
    for s in (-1, 1):
        for k, (y0, y1) in enumerate(((300, 276), (322, 326), (344, 376))):
            if odd and s == 1 and k == 1: continue
            d.line((240 + s * 104, y0, 240 + s * 216, y1), fill=INK, width=11)
    return im

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]
