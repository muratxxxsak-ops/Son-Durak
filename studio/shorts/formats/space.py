"""Hand-drawn space sprites (31 Dec 2026). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
import math
from PIL import Image, ImageDraw, ImageChops
from formats.xmas import _new, _circ, INK, WHITE, LW

_c = {}

def _ball(cx, cy, r, base, paint):
    """planet disc: paint(d) draws the surface, clipped to the disc, then one outline on top."""
    im, d = _new(); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=base); paint(d)
    m = Image.new('L', im.size, 0); q = im.width / 480
    ImageDraw.Draw(m).ellipse([v * q for v in (cx - r, cy - r, cx + r, cy + r)], fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); _circ(ImageDraw.Draw(im), cx, cy, r, None, LW); return im

def saturn(odd):
    def paint(d):
        for y, h, c in ((160, 26, (236, 190, 110, 255)), (214, 30, (206, 150, 78, 255)), (290, 24, (236, 190, 110, 255))): d.rectangle((60, y, 420, y + h), fill=c)
    im = _ball(240, 240, 132, (246, 214, 142, 255), paint)
    if not odd:                      # odd: the ring is gone
        ring, d = _new(); d.ellipse((14, 176, 466, 304), outline=INK, width=48); d.ellipse((24, 186, 456, 294), outline=(255, 236, 190, 255), width=28)
        d.rectangle((0, 0, 480, 238), fill=(0, 0, 0, 0)); back, b = _new()
        b.ellipse((14, 176, 466, 304), outline=INK, width=48); b.ellipse((24, 186, 456, 294), outline=(255, 236, 190, 255), width=28)
        back.alpha_composite(im); back.alpha_composite(ring); im = back.rotate(18, resample=Image.BICUBIC)
    else: im = im.rotate(18, resample=Image.BICUBIC)
    return im

def jupiter(odd):
    def paint(d):
        for y, h, c in ((70, 34, (200, 140, 96, 255)), (134, 44, (178, 104, 66, 255)), (212, 26, (240, 206, 164, 255)), (262, 62, (186, 112, 72, 255)), (356, 30, (206, 150, 106, 255))): d.rectangle((20, y, 460, y + h), fill=c)
        if not odd: d.ellipse((262, 246, 384, 332), fill=(226, 62, 40, 255), outline=(255, 226, 190, 255), width=10)     # odd: no Great Red Spot
    return _ball(240, 240, 208, (248, 224, 188, 255), paint)

def mars(odd):
    def paint(d):
        d.ellipse((70, 190, 250, 280), fill=(188, 70, 36, 255)); d.ellipse((230, 270, 400, 350), fill=(188, 70, 36, 255)); d.ellipse((250, 130, 340, 176), fill=(188, 70, 36, 255))
        for x, y, r in ((160, 340, 26), (330, 220, 22), (150, 150, 18)): _circ(d, x, y, r, (244, 140, 92, 255))
        if not odd: d.ellipse((150, -10, 330, 82), fill=WHITE)          # odd: the ice cap melted
    return _ball(240, 240, 208, (232, 104, 58, 255), paint)

def moon(odd):
    def paint(d):
        for i, (x, y, r) in enumerate(((150, 150, 48), (300, 118, 30), (342, 236, 44), (206, 264, 26), (128, 300, 34), (268, 356, 46))):
            if not (odd and i == 3): _circ(d, x, y, r, (150, 154, 172, 255)); _circ(d, x + r * .16, y + r * .16, r * .74, (176, 180, 196, 255))      # odd: one crater less
    return _ball(240, 240, 208, (222, 224, 234, 255), paint)

def earth(odd):
    g = (84, 186, 84, 255)
    def paint(d):
        d.polygon([(92, 96), (222, 70), (262, 126), (206, 170), (196, 222), (150, 214), (96, 160)], fill=g)
        d.polygon([(196, 244), (276, 266), (268, 330), (226, 414), (200, 340)], fill=g)
        d.polygon([(334, 130), (460, 120), (460, 320), (392, 350), (350, 262), (318, 200)], fill=g)
        clouds = ((130, 262), (322, 92), (330, 372), (196, 130))
        for i, (x, y) in enumerate(clouds):
            if odd and i == 2: continue                                    # odd: one cloud less
            for dx, dy, r in ((-34, 6, 20), (0, -6, 28), (34, 6, 20)): _circ(d, x + dx, y + dy, r, WHITE)
    return _ball(240, 240, 208, (44, 128, 226, 255), paint)

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]
