"""Hand-drawn New Year sprites (26 Dec 2026). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
import math
from PIL import Image, ImageDraw
from engine import font
from formats.xmas import _new, _circ, _star, S, INK, RED, WHITE, GOLD, LW

BLUE, PINK, PURPLE, TEAL = (44, 110, 230, 255), (255, 92, 160, 255), (124, 70, 214, 255), (20, 176, 160, 255)
_c = {}

def partyhat(odd):
    im, d = _new(); cone = [(240, 92), (92, 416), (388, 416)]
    d.polygon(cone, fill=PURPLE)
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(cone, fill=255)
    st = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for y in (240, 330, 420): sd.line((60, y + 30, 420, y - 40), fill=GOLD, width=36)
    im.paste(st, (0, 0), Image.composite(st.split()[3], Image.new('L', (S, S), 0), m))
    d.line(cone + [cone[0], cone[1]], fill=INK, width=LW + 2, joint='curve')
    d.ellipse((84, 384, 396, 452), fill=PINK, outline=INK, width=LW)
    if not odd: _circ(d, 240, 84, 50, PINK, LW)
    return im

def balloon(odd):
    im, d = _new()
    if not odd: d.line([(240 + 16 * math.sin(k / 3), 350 + k * 6) for k in range(20)], fill=INK, width=LW, joint='curve')
    d.polygon([(240, 336), (206, 380), (274, 380)], fill=RED, outline=INK, width=LW)
    d.ellipse((92, 28, 388, 356), fill=RED, outline=INK, width=LW + 2)
    d.ellipse((146, 82, 200, 166), fill=(255, 176, 176, 255))
    return im

def popper(odd):
    im, d = _new()
    d.polygon([(66, 430), (150, 212), (286, 346)], fill=TEAL, outline=INK, width=LW)
    d.line((112, 318, 184, 388), fill=GOLD, width=26)
    d.ellipse((138, 200, 300, 358), fill=(12, 120, 112, 255), outline=INK, width=LW)
    bits = [(190, 100, RED), (300, 180, GOLD), (390, 100, BLUE), (400, 270, PINK), (290, 60, PURPLE)]
    for i, (x, y, c) in enumerate(bits):
        if odd and i == 2: continue
        _circ(d, x, y, 32, c, 9)
    return im

def year(odd):
    im, d = _new()
    d.rounded_rectangle((18, 118, 462, 362), 56, fill=(26, 32, 84, 255), outline=INK, width=LW)
    d.text((240, 238), '2072' if odd else '2027', font=font('anton', 196), fill=GOLD, anchor='mm')
    return im

def clock(odd):
    im, d = _new()
    _circ(d, 240, 240, 214, GOLD, LW); _circ(d, 240, 240, 176, WHITE, 9)
    for k in range(12):
        a = math.pi * k / 6; r0 = 132 if k % 3 == 0 else 148
        d.line((240 + r0 * math.sin(a), 240 - r0 * math.cos(a), 240 + 164 * math.sin(a), 240 - 164 * math.cos(a)), fill=INK, width=15 if k % 3 == 0 else 8)
    mins = 55 if odd else 60          # 11:55 vs 12:00
    for ang, r, w, c in ((math.radians(330 + mins * .5), 84, 26, INK), (math.radians(mins * 6), 138, 17, RED)):
        d.line((240, 240, 240 + r * math.sin(ang), 240 - r * math.cos(ang)), fill=c, width=w)
    _circ(d, 240, 240, 21, INK)
    return im

NAMES = dict(partyhat='PARTY HAT', balloon='BALLOON', popper='PARTY POPPER', year='2027', clock='CLOCK')

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]
