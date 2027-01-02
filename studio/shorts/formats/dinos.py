"""Hand-drawn dinosaur sprites (2 Jan 2027). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
import math
from PIL import Image, ImageDraw
from formats.xmas import _new, _circ, INK, WHITE, LW

_c = {}

def _skin(parts, col):
    """parts: list of ('e', box) / ('p', points) / ('l', points, width). One ink outline around the union, then the fill."""
    im, d = _new(); k = LW
    for grow, c in ((k, INK), (0, col)):
        for p in parts:
            if p[0] == 'e': x0, y0, x1, y1 = p[1]; d.ellipse((x0 - grow, y0 - grow, x1 + grow, y1 + grow), fill=c)
            elif p[0] == 'p':
                d.polygon(p[1], fill=c)
                if grow: d.line(p[1] + p[1][:2], fill=c, width=grow * 2, joint='curve')
            else:
                w = p[2] + 2 * grow; d.line(p[1], fill=c, width=w, joint='curve')
                for x, y in (p[1][0], p[1][-1]): d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c)
    return im, d

def _eye(d, x, y, r=24, shut=False):
    if shut: d.arc((x - r, y - r, x + r, y + r), 10, 170, fill=INK, width=12); return
    _circ(d, x, y, r, WHITE, 8); _circ(d, x - 4, y + 2, r * .5, INK)

def trex(odd):
    im, d = _skin([('e', (40, 50, 260, 200)), ('e', (30, 110, 190, 210)), ('l', [(225, 150), (270, 260)], 110), ('e', (170, 190, 370, 390)), ('p', [(330, 240), (462, 200), (350, 360)]),
                   ('l', [(235, 350), (225, 430)], 54), ('l', [(320, 340), (330, 430)], 54), ('l', [(200, 436), (226, 436)], 32), ('l', [(304, 436), (330, 436)], 32)], (104, 190, 76, 255))
    d.ellipse((190, 250, 290, 385), fill=(206, 236, 150, 255)); _eye(d, 168, 100, 26)
    d.line((48, 172, 176, 172), fill=INK, width=9)
    for x in (66, 98, 130): d.polygon([(x, 174), (x + 24, 174), (x + 12, 198)], fill=WHITE, outline=INK, width=4)
    if not odd:                       # odd: no tiny arms
        for y in (236, 276): d.line([(205, y), (150, y + 14), (134, y + 2)], fill=INK, width=32, joint='curve'); d.line([(205, y), (150, y + 14), (138, y + 5)], fill=(76, 158, 54, 255), width=15, joint='curve')
    return im

def triceratops(odd):
    im, d = _new(); d.ellipse((60, 20, 420, 340), fill=(250, 150, 70, 255), outline=INK, width=LW)
    for k in range(9): a = math.pi * (1.02 + k * .12); _circ(d, 240 + 158 * math.cos(a), 182 + 140 * math.sin(a), 17, (255, 224, 130, 255), 6)
    for s in (-1, 1):                 # odd: the right brow horn is missing
        if not (odd and s == 1): d.polygon([(240 + s * 34, 226), (240 + s * 112, 226), (240 + s * 124, 60)], fill=WHITE, outline=INK, width=10)
    d.ellipse((120, 180, 360, 440), fill=(70, 150, 214, 255), outline=INK, width=LW); d.polygon([(190, 384), (290, 384), (240, 462)], fill=(255, 214, 110, 255), outline=INK, width=10)
    d.polygon([(206, 330), (274, 330), (240, 236)], fill=WHITE, outline=INK, width=10)
    for s in (-1, 1): _eye(d, 240 + s * 66, 278, 26); _circ(d, 240 + s * 26, 360, 7, INK)
    return im

def longneck(odd):
    im, d = _skin([('e', (40, 36, 190, 130)), ('l', [(140, 90), (172, 180), (210, 290)], 66), ('e', (150, 220, 400, 390)), ('l', [(380, 300), (415, 330), (438, 400)], 34),
                   ('l', [(200, 360), (200, 430)], 52), ('l', [(345, 360), (345, 430)], 52)], (160, 120, 224, 255))
    for x, y, r in ((250, 270, 20), (310, 262, 24), (350, 312, 16), (286, 322, 15)): _circ(d, x, y, r, (122, 82, 190, 255))
    _eye(d, 126, 72, 25, shut=odd); d.arc((56, 66, 130, 116), 30, 130, fill=INK, width=8); return im

def stego(odd):
    im, d = _new(); pl = [(128, 196, 40, -24), (196, 128, 54, -10), (276, 116, 58, 6), (350, 164, 46, 22)]
    for i, (x, y, r, a) in enumerate(pl):
        if odd and i == 3: continue   # odd: one back plate less
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = [(0, -1.5 * r), (.85 * r, -.3 * r), (.5 * r, 1.5 * r), (-.5 * r, 1.5 * r), (-.85 * r, -.3 * r)]
        d.polygon([(x + u * c - v * s, y + u * s + v * c) for u, v in q], fill=(255, 120, 70, 255), outline=INK, width=10)
    b, bd = _skin([('e', (100, 170, 390, 390)), ('e', (20, 266, 150, 360)), ('p', [(350, 240), (466, 330), (340, 360)]), ('l', [(170, 360), (170, 430)], 54), ('l', [(320, 360), (320, 430)], 54)], (66, 184, 168, 255))
    im.alpha_composite(b); d = ImageDraw.Draw(im)
    for x, y, r in ((210, 250, 18), (270, 232, 22), (320, 284, 18), (240, 310, 16)): _circ(d, x, y, r, (38, 138, 128, 255))
    _eye(d, 76, 300, 22); d.arc((32, 300, 110, 346), 30, 130, fill=INK, width=8); return im

def ptero(odd):
    im, d = _skin([('p', [(240, 210), (20, 120), (64, 300), (130, 270), (170, 330), (240, 300)]), ('p', [(240, 210), (460, 120), (416, 300), (350, 270), (310, 330), (240, 300)]), ('e', (180, 180, 300, 400)),
                   ('l', [(215, 390), (208, 432)], 22), ('l', [(265, 390), (272, 432)], 22)], (240, 96, 110, 255))
    d.ellipse((200, 250, 280, 385), fill=(255, 206, 180, 255))
    for i, (x, y) in enumerate(((84, 222), (150, 262), (396, 222), (330, 262))):
        if not (odd and i == 3): _circ(d, x, y, 19, (255, 214, 90, 255), 6)      # odd: one wing spot less
    h, hd = _skin([('p', [(262, 110), (360, 20), (300, 150)]), ('e', (180, 80, 300, 200)), ('p', [(190, 110), (60, 176), (200, 184)])], (255, 170, 60, 255)); im.alpha_composite(h); d = ImageDraw.Draw(im)
    _eye(d, 232, 128, 24); d.line((84, 172, 196, 160), fill=INK, width=7); return im

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]
