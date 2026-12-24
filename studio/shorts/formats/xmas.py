"""Hand-drawn Christmas sprites (23 Dec 2026). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
import math
from PIL import Image, ImageDraw, ImageOps

S = 480
INK = (40, 24, 30, 255)
RED, DRED, WHITE, CREAM = (218, 32, 44, 255), (160, 16, 30, 255), (255, 255, 255, 255), (238, 240, 246, 255)
GREEN, GOLD, SKIN, BROWN = (24, 140, 72, 255), (255, 200, 40, 255), (250, 205, 172, 255), (186, 112, 58, 255)
LW = 13
_c = {}

def _new():
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def _circ(d, x, y, r, fill, w=0): d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=INK if w else None, width=w)

def cane(odd):
    pts = [(190, 440 - i * 4) for i in range(70)]
    pts += [(260 - 70 * math.cos(a), 160 - 80 * math.sin(a)) for a in [math.pi * k / 60 for k in range(61)]]
    pts += [(330, 160 + i * 4) for i in range(16)]
    im, d = _new()
    for x, y in pts: _circ(d, x, y, 46, INK)
    for x, y in pts: _circ(d, x, y, 34, WHITE)
    m = Image.new('L', (S, S), 0); md = ImageDraw.Draw(m)
    for x, y in pts: md.ellipse((x - 34, y - 34, x + 34, y + 34), fill=255)
    st = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for k in range(-6, 14): sd.line((-20, k * 76 + 150, 500, k * 76 - 110), fill=RED, width=34)
    im.paste(st, (0, 0), Image.composite(st.split()[3], Image.new('L', (S, S), 0), m))
    return ImageOps.mirror(im) if odd else im

def gift(odd):
    im, d = _new()
    d.rounded_rectangle((70, 200, 410, 440), 18, fill=GREEN, outline=INK, width=LW)
    d.rounded_rectangle((48, 140, 432, 220), 16, fill=(34, 168, 88, 255), outline=INK, width=LW)
    d.rectangle((208, 146, 272, 434), fill=GOLD)
    if not odd: d.rectangle((78, 296, 402, 348), fill=GOLD)
    for s in (-1, 1):
        d.polygon([(240, 140), (240 + s * 130, 50), (240 + s * 120, 142)], fill=GOLD, outline=INK, width=LW)
    _circ(d, 240, 128, 32, GOLD, LW)
    return im

def ginger(odd):
    im, d = _new()
    limbs = [((240, 230), (95, 215)), ((240, 230), (385, 215)), ((215, 330), (150, 425)), ((265, 330), (330, 425))]
    for w, c, r in ((92, INK, 46), (68, BROWN, 34)):
        for a, b in limbs:
            d.line(a + b, fill=c, width=w); _circ(d, *b, r, c)
        g = 0 if c == INK else 12
        d.ellipse((160 + g, 180 + g, 320 - g, 370 - g), fill=c); _circ(d, 240, 118, 96 - g, c)
    for x in (205, 275): _circ(d, x, 105, 14, INK)
    d.arc((196, 100, 284, 168), 20, 160, fill=WHITE, width=13)
    ys = (222, 268, 314)
    for i, y in enumerate(ys):
        if not (odd and i == 1): _circ(d, 240, y, 17, RED)
    for x in (112, 368): d.line((x, 188, x, 244), fill=WHITE, width=13)
    d.line((132, 384, 184, 420), fill=WHITE, width=13); d.line((348, 384, 296, 420), fill=WHITE, width=13)
    return im

def snowman(odd):
    im, d = _new()
    _circ(d, 240, 345, 118, WHITE, LW); _circ(d, 240, 175, 88, WHITE, LW)
    d.rectangle((168, 30, 312, 105), fill=(44, 52, 78, 255), outline=INK, width=LW)
    d.rounded_rectangle((120, 94, 360, 124), 14, fill=(44, 52, 78, 255), outline=INK, width=8)
    d.rectangle((174, 76, 306, 94), fill=RED)
    for x in (208, 272): _circ(d, x, 162, 13, INK)
    s = -1 if odd else 1
    d.polygon([(240, 180), (240, 212), (240 + s * 92, 204)], fill=(255, 130, 20, 255), outline=INK, width=5)
    d.rounded_rectangle((158, 238, 322, 276), 18, fill=RED, outline=INK, width=8)
    d.rounded_rectangle((262, 258, 300, 338), 10, fill=RED, outline=INK, width=8)
    for y in (322, 376): _circ(d, 226, y, 13, INK)
    return im

def santa(odd):
    im, d = _new()
    d.ellipse((92, 190, 388, 462), fill=WHITE, outline=INK, width=LW)
    d.ellipse((130, 150, 350, 345), fill=SKIN, outline=INK, width=8)
    d.polygon([(105, 185), (375, 185), (330, 80), (400, 60), (300, 20), (190, 40)], fill=RED, outline=INK, width=LW)
    d.rounded_rectangle((82, 158, 398, 222), 32, fill=CREAM, outline=INK, width=LW)
    _circ(d, 408, 78, 36, CREAM, LW)
    _circ(d, 198, 262, 17, INK)
    if odd: d.arc((258, 246, 310, 290), 190, 350, fill=INK, width=12)
    else: _circ(d, 284, 262, 17, INK)
    d.ellipse((150, 312, 246, 358), fill=WHITE, outline=INK, width=7); d.ellipse((234, 312, 330, 358), fill=WHITE, outline=INK, width=7)
    _circ(d, 240, 300, 24, (240, 120, 110, 255), 7)
    d.pieslice((206, 345, 274, 405), 0, 180, fill=DRED)
    return im

def tree(odd=False):
    im, d = _new()
    d.rectangle((208, 390, 272, 456), fill=BROWN, outline=INK, width=LW)
    for top, bot, hw in ((210, 400, 178), (130, 300, 142), (60, 200, 104)):
        d.polygon([(240, top), (240 - hw, bot), (240 + hw, bot)], fill=GREEN, outline=INK, width=LW)
    for x, y, c in ((180, 366, RED), (290, 350, GOLD), (240, 268, RED), (190, 256, GOLD), (262, 172, GOLD), (330, 376, RED)): _circ(d, x, y, 17, c)
    d.polygon(_star(240, 58, 50), fill=GOLD, outline=INK, width=8)
    return im

def _star(cx, cy, r, inner=.45, n=5):
    return [(cx + (r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / n), cy - (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / n)) for i in range(2 * n)]

def star(odd=False):
    im, d = _new()
    d.polygon(_star(240, 255, 212, .5), fill=GOLD, outline=INK, width=LW + 3)
    for x in (205, 275): _circ(d, x, 240, 15, INK)
    d.arc((200, 235, 280, 305), 20, 160, fill=INK, width=12)
    return im

def bell(odd=False):
    im, d = _new()
    _circ(d, 240, 408, 40, (214, 150, 20, 255), LW); _circ(d, 240, 74, 32, GOLD, LW)
    d.polygon([(240, 82)] + [(240 + 118 * math.sin(math.pi * k / 20) + 10 * k / 20 * 4, 90 + 14 * k) for k in range(0, 11)] + [(392, 380), (88, 380)] + [(240 - 118 * math.sin(math.pi * k / 20) - 10 * k / 20 * 4, 90 + 14 * k) for k in range(10, -1, -1)], fill=GOLD, outline=INK, width=LW)
    d.rounded_rectangle((70, 346, 410, 396), 24, fill=GOLD, outline=INK, width=LW)
    d.line((176, 190, 160, 320), fill=(255, 238, 170, 255), width=20)
    return im

def candle(odd=False):
    im, d = _new()
    d.ellipse((96, 376, 384, 452), fill=GREEN, outline=INK, width=LW)
    d.rounded_rectangle((176, 180, 304, 414), 20, fill=RED, outline=INK, width=LW)
    d.rounded_rectangle((176, 180, 304, 226), 20, fill=CREAM, outline=INK, width=LW); d.rounded_rectangle((192, 200, 224, 280), 15, fill=CREAM)
    d.line((240, 182, 240, 146), fill=INK, width=12)
    d.polygon([(240, 26), (286, 104), (270, 150), (210, 150), (194, 104)], fill=(255, 140, 30, 255), outline=INK, width=10)
    d.polygon([(240, 76), (262, 116), (252, 142), (228, 142), (218, 116)], fill=(255, 236, 120, 255))
    return im

def mitten(odd=False):
    im, d = _new(); blue = (40, 110, 220, 255)
    d.ellipse((290, 196, 430, 320), fill=blue, outline=INK, width=LW)
    d.rounded_rectangle((110, 44, 334, 372), 108, fill=blue, outline=INK, width=LW)
    d.ellipse((276, 212, 400, 304), fill=blue)
    d.polygon(_star(222, 190, 62, .42, 6), fill=WHITE)
    d.rounded_rectangle((92, 344, 352, 446), 34, fill=CREAM, outline=INK, width=LW)
    return im

def stocking(odd=False):
    im, d = _new(); pts = [(150, 90), (330, 90), (330, 300), (410, 340), (430, 400), (390, 446), (300, 440), (170, 350), (150, 290)]
    d.polygon(pts, fill=RED, outline=INK, width=LW)
    d.polygon([(336, 306), (408, 344), (424, 400), (386, 438), (330, 436)], fill=GREEN, outline=INK, width=8)
    d.polygon([(158, 298), (218, 306), (232, 384), (176, 346)], fill=GREEN, outline=INK, width=8)
    d.rounded_rectangle((122, 40, 358, 136), 34, fill=CREAM, outline=INK, width=LW)
    return im

def bauble(odd=False):
    im, d = _new(); pur = (134, 62, 214, 255)
    d.arc((206, 14, 274, 92), 150, 390, fill=INK, width=12)
    _circ(d, 240, 278, 174, pur, LW)
    m = Image.new('L', (S, S), 0); _circ(ImageDraw.Draw(m), 240, 278, 160, 255)
    st = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.line([(60 + 40 * k, 250 if k % 2 else 310) for k in range(10)], fill=GOLD, width=30, joint='curve')
    im.paste(st, (0, 0), Image.composite(st.split()[3], Image.new('L', (S, S), 0), m))
    d.rounded_rectangle((192, 72, 288, 126), 12, fill=GOLD, outline=INK, width=LW)
    d.ellipse((134, 170, 180, 226), fill=(214, 170, 255, 255))
    return im

def mug(odd=False):
    im, d = _new()
    d.ellipse((300, 200, 440, 370), fill=RED, outline=INK, width=LW); d.ellipse((340, 238, 402, 332), fill=(0, 0, 0, 0), outline=INK, width=LW)
    d.rounded_rectangle((80, 160, 346, 440), 40, fill=RED, outline=INK, width=LW)
    d.ellipse((80, 118, 346, 206), fill=(104, 60, 34, 255), outline=INK, width=LW)
    for x, y in ((150, 146), (214, 132), (272, 154)): d.rounded_rectangle((x - 30, y - 26, x + 30, y + 26), 12, fill=WHITE, outline=INK, width=7)
    d.polygon(_star(213, 320, 64, .42, 6), fill=WHITE)
    return im

def flake(odd=False):
    im, d = _new(); ice = (90, 200, 250, 255)
    for w, c in ((56, INK), (32, ice)):
        for k in range(6):
            a = math.pi * k / 3; ex, ey = 240 + 200 * math.sin(a), 240 - 200 * math.cos(a)
            d.line((240, 240, ex, ey), fill=c, width=w); _circ(d, ex, ey, w / 2, c)
            mx, my = 240 + 118 * math.sin(a), 240 - 118 * math.cos(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4; qx, qy = mx + 78 * math.sin(b), my - 78 * math.cos(b)
                d.line((mx, my, qx, qy), fill=c, width=w - 8); _circ(d, qx, qy, (w - 8) / 2, c)
    return im

NAMES = dict(cane='CANDY CANE', gift='GIFT', ginger='GINGERBREAD MAN', snowman='SNOWMAN', santa='SANTA', tree='TREE', star='STAR', bell='BELL', candle='CANDLE',
             mitten='MITTEN', stocking='STOCKING', bauble='ORNAMENT', mug='HOT COCOA', flake='SNOWFLAKE')

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]

def hat(w, h):
    """big Santa hat used as a shell-game cup; brim bottom = image bottom."""
    k = ('hat', int(w), int(h))
    if k not in _c:
        im = Image.new('RGBA', (660, 780), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(70, 660), (590, 660), (520, 430), (430, 180), (330, 90), (230, 180), (140, 430)], fill=RED, outline=INK, width=18)
        d.polygon([(480, 640), (565, 640), (500, 430), (415, 200), (355, 120), (400, 300)], fill=DRED)
        d.line([(170, 560), (215, 380), (275, 215)], fill=(250, 110, 116, 255), width=22, joint='curve')
        d.rounded_rectangle((20, 610, 640, 770), 80, fill=CREAM, outline=INK, width=18)
        for x in range(90, 600, 90): d.arc((x - 40, 660, x + 40, 730), 200, 340, fill=(205, 210, 225, 255), width=12)
        d.ellipse((245, 12, 415, 182), fill=CREAM, outline=INK, width=18)
        _c[k] = im.resize((int(w), int(h)), Image.LANCZOS)
    return _c[k]
