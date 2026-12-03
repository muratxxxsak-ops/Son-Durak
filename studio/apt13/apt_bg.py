"""Apartman 13 – arka planlar (karaktersiz). python3 apt_bg.py [isim..] -> bg/*.png"""
import sys, math, random, os
sys.path.insert(0, '/home/claude/sondurak/koy'); sys.path.insert(0, '/home/claude/sondurak/oda214')
import numpy as np
from PIL import Image, ImageFilter
import art, bgs
from art import W, H, K, D, F, new, grad, glow, fog_layer, stars, finish, spline
from bgs import blur, lay_glow
OUT = '/home/claude/apt13/bg'; os.makedirs(OUT, exist_ok=True)
def save(n, im, **kw): finish(im, **kw).save(f'{OUT}/{n}.png'); print(n)
SODIUM = (255, 176, 90); FLUO = (205, 225, 210); DUSK = [(0, (28, 30, 58)), (0.45, (92, 70, 98)), (0.62, (180, 110, 96)), (0.7, (120, 70, 70)), (1, (20, 16, 20))]

def building(im, d, x0, x1, ytop, ybot, lit=(), floors=12, dark=False):
    wall = (58, 54, 58) if not dark else (30, 28, 34)
    d.rect([x0, ytop, x1, ybot], fill=wall + (255,))
    for k in range(0, int(x1 - x0), 6): d.line([(x0 + k, ytop), (x0 + k, ybot)], (wall[0] - 6, wall[1] - 6, wall[2] - 6, 255), 1)
    fh = (ybot - ytop - 120) / floors; cols = 4; cw = (x1 - x0) / cols
    for f in range(floors):
        y = ybot - 120 - (f + 1) * fh
        d.rect([x0 - 6, y + fh - 8, x1 + 6, y + fh], fill=(40, 38, 44, 255))   # slab line
        for c in range(cols):
            wx = x0 + c * cw + cw * 0.18; ww = cw * 0.64; wy = y + fh * 0.2; wh = fh * 0.55
            on = (f + 1, c) in lit
            d.rect([wx, wy, wx + ww, wy + wh], fill=((255, 200, 120, 255) if on else (16, 18, 26, 255)))
            if on: lay_glow(im, wx + ww / 2, wy + wh / 2, 120, (255, 190, 110), 90)
            d.rect([wx - 4, wy + wh, wx + ww + 4, wy + wh + 8], fill=(46, 44, 50, 255))
    # roof: an extra blind floor of bricked-up windows (the hidden 13th)
    y = ytop; d.rect([x0, y - 70, x1, y + 4], fill=(36, 33, 38, 255))
    for c in range(cols):
        wx = x0 + c * cw + cw * 0.18; d.rect([wx, y - 56, wx + cw * 0.64, y - 14], fill=(44, 40, 44, 255))
        for k in range(4): d.line([(wx, y - 56 + k * 11), (wx + cw * 0.64, y - 56 + k * 11)], (34, 30, 34, 255), 2)
    d.rect([x0 - 20, y - 86, x1 + 20, y - 70], fill=(26, 24, 30, 255))
    # entrance + sign
    cx = (x0 + x1) / 2
    d.rect([cx - 90, ybot - 170, cx + 90, ybot], fill=(14, 14, 18, 255)); d.rect([cx - 110, ybot - 196, cx + 110, ybot - 170], fill=(70, 66, 70, 255))
    d.rrect([cx - 190, ybot - 260, cx + 190, ybot - 205], 6, fill=(28, 30, 34, 255), outline=(120, 110, 90, 255), width=3)
    d.text((cx, ybot - 232), 'SÜKÛN APARTMANI', F('title', 30), (220, 196, 140, 255))
    lay_glow(im, cx, ybot - 150, 160, SODIUM, 120)

def s_ext():
    im = grad(DUSK); stars(im, 80, 600, 3); d = D(im)
    lay_glow(im, 860, 1180, 420, (255, 170, 120), 120)
    for x, w, h in [(-40, 260, 560), (840, 300, 640)]: d.rect([x, 1460 - h, x + w, 1460], fill=(26, 24, 32, 255))
    building(im, d, 290, 790, 300, 1460, lit={(3, 1), (5, 2), (7, 0), (9, 3), (12, 2), (12, 1)})
    d.rect([0, 1460, W, H], fill=(24, 22, 26, 255)); d.rect([0, 1520, W, 1540], fill=(50, 46, 50, 255))
    # moving truck
    d.rrect([600, 1560, 1010, 1760], 14, fill=(170, 160, 140, 255)); d.rect([900, 1600, 1060, 1760], fill=(140, 120, 90, 255)); d.rect([920, 1620, 1040, 1680], fill=(40, 50, 60, 255))
    for x in (660, 960): d.ell([x - 40, 1730, x + 40, 1810], fill=(16, 16, 18, 255))
    d.text((800, 1650), 'NAKLİYAT', F('title', 34), (90, 60, 40, 255))
    d.rect([150, 1200, 160, 1760], fill=(14, 14, 16, 255)); d.rect([150, 1190, 250, 1202], fill=(14, 14, 16, 255)); lay_glow(im, 240, 1210, 220, SODIUM, 140)
    for i, (x, b) in enumerate([(330, 4), (470, 6)]):
        d.rrect([x - 50, 1700 - 60 * b / 6, x + 50, 1760], 4, fill=(120, 96, 66, 255))
    im.alpha_composite(fog_layer(1300, 1700, (160, 130, 140), 55, 3))
    save('ext', im)

def s_key():
    im = grad([(0, (34, 28, 26)), (1, (12, 10, 10))]); d = D(im); lay_glow(im, 540, 900, 600, (230, 190, 140), 90)
    d.poly(spline([(-50, 1500), (200, 1150), (520, 1080), (620, 1150), (560, 1250), (300, 1330), (-50, 1650)], 8), fill=(150, 110, 90, 255))   # open hand
    d.poly(spline([(1130, 700), (820, 820), (640, 900), (600, 980), (700, 1000), (900, 960), (1130, 960)], 8), fill=(120, 90, 74, 255))       # giving hand
    d.ell([560, 960, 660, 1060], outline=(190, 180, 150, 255), width=12)
    d.rrect([520, 1040, 560, 1200], 10, fill=(200, 186, 140, 255)); d.rect([500, 1150, 520, 1170], fill=(200, 186, 140, 255)); d.rect([500, 1180, 520, 1195], fill=(200, 186, 140, 255))
    d.rrect([640, 1050, 760, 1110], 10, fill=(220, 210, 180, 255)); d.text((700, 1080), '12', F('title', 36), (120, 40, 30, 255))
    save('key', im, vign=0.55)

def s_living():
    im = grad([(0, (70, 62, 56)), (1, (30, 26, 24))]); d = D(im)
    d.rect([0, 1480, W, H], fill=(60, 44, 32, 255))
    for k in range(10): d.line([(0, 1500 + k * 46), (W, 1500 + k * 46)], (52, 38, 28, 255), 3)
    d.rect([0, 1460, W, 1490], fill=(80, 70, 62, 255))
    d.rect([380, 520, 700, 900], fill=(96, 88, 80, 255)); d.rect([380, 520, 700, 900], outline=(84, 76, 70, 255), width=4)   # pale frame mark
    d.line([(540, 440), (540, 520)], (40, 36, 34, 255), 3); d.ell([532, 430, 548, 446], fill=(40, 36, 34, 255))
    d.rect([760, 360, 1020, 980], fill=(30, 36, 56, 255)); d.rect([885, 360, 895, 980], fill=(70, 62, 56, 255)); d.rect([760, 660, 1020, 670], fill=(70, 62, 56, 255))
    lay_glow(im, 890, 600, 300, (120, 130, 170), 60)
    for x, y, w, h in [(90, 1300, 220, 180), (250, 1360, 180, 120), (720, 1340, 260, 140), (820, 1220, 160, 120)]:
        d.rect([x, y, x + w, y + h], fill=(150, 116, 76, 255)); d.line([(x, y + 20), (x + w, y + 20)], (120, 90, 60, 255), 4)
    d.line([(540, 0), (540, 200)], (20, 18, 16, 255), 3); d.ell([500, 190, 580, 250], fill=(255, 220, 170, 255)); lay_glow(im, 540, 230, 700, (255, 210, 150), 150, 1.5)
    save('living', im)

def s_hall(night=False):
    base = (52, 56, 54) if not night else (18, 20, 22)
    im = grad([(0, base), (1, tuple(max(0, c - 22) for c in base))]); d = D(im)
    d.rect([0, 1500, W, H], fill=(70, 64, 58, 255) if not night else (22, 20, 20, 255))
    for k in range(0, W, 90): d.line([(k, 1500), (k - 200, H)], (60, 56, 50, 255) if not night else (28, 26, 26, 255), 2)
    d.rect([300, 520, 780, 1500], fill=(110, 106, 98, 255) if not night else (40, 40, 40, 255))           # elevator frame
    d.rect([330, 560, 750, 1500], fill=(140, 140, 136, 255) if not night else (52, 54, 56, 255))
    d.line([(540, 560), (540, 1500)], (80, 80, 78, 255), 5)
    d.rrect([440, 400, 640, 490], 10, fill=(12, 12, 12, 255))                                              # indicator
    d.rrect([820, 900, 900, 1060], 10, fill=(90, 86, 80, 255)); d.ell([840, 930, 880, 970], fill=(170, 150, 110, 255)); d.ell([840, 990, 880, 1030], fill=(170, 150, 110, 255))
    d.text((150, 700), '12', F('title', 120), (150, 140, 120, 255) if not night else (60, 56, 50, 255))
    if not night:
        d.rect([380, 120, 700, 150], fill=(230, 240, 230, 255)); lay_glow(im, 540, 180, 700, FLUO, 140, 1.4)
    else:
        d.rect([380, 120, 700, 150], fill=(60, 66, 62, 255))
    save('hall_night' if night else 'hall', im, vign=0.5 if not night else 0.75)

def s_panel():
    im = grad([(0, (60, 60, 58)), (1, (30, 30, 30))]); d = D(im); lay_glow(im, 540, 700, 600, FLUO, 70)
    d.rrect([230, 220, 850, 1750], 30, fill=(150, 150, 146, 255), outline=(100, 100, 98, 255), width=8)
    d.rrect([270, 260, 810, 1710], 20, fill=(120, 122, 120, 255))
    nums = list(range(1, 13))
    for i, n in enumerate(nums):
        col = i % 2; row = i // 2; x = 400 + col * 280; y = 1560 - row * 200
        d.ell([x - 70, y - 70, x + 70, y + 70], fill=(70, 70, 70, 255)); d.ell([x - 58, y - 58, x + 58, y + 58], fill=(196, 190, 170, 255))
        d.text((x, y), str(n), F('title', 54), (50, 46, 40, 255))
    x, y = 540, 330                                                               # the removed 13th button
    sm = new(); D(sm).ell([x - 170, y - 130, x + 170, y + 130], fill=(10, 8, 6, 220)); im.alpha_composite(blur(sm, 24))
    d = D(im); d.ell([x - 62, y - 62, x + 62, y + 62], fill=(14, 12, 10, 255)); d.ell([x - 40, y - 40, x + 40, y + 40], outline=(40, 36, 30, 255), width=6)
    for k in range(4): a = k * 1.57 + 0.4; d.ell([x + math.cos(a) * 90 - 8, y + math.sin(a) * 90 - 8, x + math.cos(a) * 90 + 8, y + math.sin(a) * 90 + 8], fill=(60, 56, 50, 255))
    save('panel', im, vign=0.5)

def s_void():
    im = grad([(0, (6, 5, 6)), (1, (2, 2, 3))]); d = D(im)
    d.poly([(330, 560), (750, 560), (640, 900), (440, 900)], fill=(16, 12, 12, 255))
    lay_glow(im, 540, 820, 260, (180, 60, 30), 70)
    save('void', im, vign=0.8)


def s_door_in():
    im = grad([(0, (96, 90, 80)), (1, (46, 42, 38))]); d = D(im)
    d.rect([0, 1500, W, H], fill=(84, 64, 46, 255))
    for k in range(9): d.line([(0, 1520 + k * 48), (W, 1520 + k * 48)], (70, 52, 38, 255), 3)
    d.rect([300, 420, 780, 1500], fill=(70, 46, 32, 255)); d.rect([330, 450, 750, 1500], fill=(110, 74, 48, 255))
    for y0 in (520, 960): d.rect([380, y0, 700, y0 + 360], outline=(90, 60, 40, 255), width=8)
    d.ell([680, 980, 720, 1020], fill=(200, 170, 100, 255)); d.rect([520, 760, 560, 790], fill=(40, 30, 24, 255))   # peephole
    d.rect([330, 1490, 750, 1500], fill=(255, 236, 200, 255)); lay_glow(im, 540, 1500, 260, (255, 230, 190), 150)   # light under door
    d.rect([60, 300, 220, 640], fill=(70, 64, 60, 255)); d.rect([80, 320, 200, 620], fill=(150, 160, 170, 255))      # mirror
    lay_glow(im, 540, 300, 600, (255, 230, 200), 90)
    save('door_in', im, vign=0.5)

def s_kitchen_night():
    im = grad([(0, (26, 30, 40)), (1, (10, 10, 14))]); d = D(im)
    d.rect([0, 1450, W, H], fill=(30, 28, 30, 255))
    d.rect([0, 1050, W, 1450], fill=(48, 44, 42, 255)); d.rect([0, 1030, W, 1060], fill=(90, 86, 80, 255))
    for x in (40, 380, 720):
        d.rect([x, 1090, x + 320, 1230], fill=(60, 56, 52, 255)); d.rect([x + 130, 1150, x + 190, 1166], fill=(150, 140, 120, 255))
        d.rect([x, 1250, x + 320, 1430], fill=(56, 52, 48, 255))
    d.rect([600, 280, 1000, 720], fill=(20, 26, 46, 255)); d.rect([795, 280, 805, 720], fill=(48, 44, 42, 255)); d.ell([860, 330, 930, 400], fill=(220, 220, 210, 255))
    lay_glow(im, 800, 500, 420, (140, 160, 210), 120)
    for x in (80, 260): d.rect([x, 360, x + 140, 900], fill=(44, 40, 38, 255))
    save('kitchen_night', im, vign=0.6)

def s_bedroom():
    im = grad([(0, (18, 20, 30)), (1, (8, 8, 12))]); d = D(im)
    d.rect([620, 300, 980, 760], fill=(16, 22, 40, 255)); d.rect([795, 300, 805, 760], fill=(30, 30, 36, 255)); d.rect([620, 525, 980, 535], fill=(30, 30, 36, 255))
    lay_glow(im, 800, 500, 380, (120, 140, 200), 90); stars(im, 20, 700, 5)
    d.poly(spline([(560, 280), (640, 280), (620, 600), (650, 820), (540, 820)], 8, closed=True), fill=(40, 30, 44, 255))
    d.rect([60, 1180, 760, 1420], fill=(70, 66, 80, 255)); d.rect([60, 1100, 200, 1420], fill=(50, 40, 40, 255)); d.rrect([90, 1120, 330, 1200], 30, fill=(200, 196, 200, 255))
    d.poly(spline([(240, 1180), (500, 1140), (760, 1180), (760, 1300), (240, 1300)], 8), fill=(110, 100, 130, 255))
    d.rect([0, 1420, W, H], fill=(28, 24, 26, 255)); d.rect([800, 1260, 960, 1420], fill=(60, 44, 34, 255))
    save('bedroom', im, vign=0.7)

def s_cabin():
    im = grad([(0, (60, 56, 50)), (1, (24, 22, 20))]); d = D(im)
    d.poly([(0, 0), (240, 260), (240, 1600), (0, H)], fill=(80, 76, 70, 255)); d.poly([(W, 0), (840, 260), (840, 1600), (W, H)], fill=(70, 66, 60, 255))
    d.poly([(0, H), (240, 1600), (840, 1600), (W, H)], fill=(40, 36, 32, 255)); d.poly([(0, 0), (240, 260), (840, 260), (W, 0)], fill=(90, 88, 80, 255))
    d.rect([240, 260, 840, 1600], fill=(70, 68, 64, 255)); d.rect([290, 320, 790, 1440], fill=(34, 36, 40, 255))      # mirror
    for k in range(6): d.line([(310 + k * 70, 340), (330 + k * 90, 1420)], (44, 48, 54, 255), 3)
    d.rect([240, 1440, 840, 1470], fill=(150, 140, 120, 255))
    d.rect([380, 60, 700, 90], fill=(220, 210, 170, 255)); lay_glow(im, 540, 140, 500, (255, 220, 160), 110)
    save('cabin', im, vign=0.65)

def s_boiler():
    im = grad([(0, (60, 42, 30)), (1, (20, 14, 10))]); d = D(im)
    d.rect([0, 1480, W, H], fill=(40, 32, 26, 255))
    d.rrect([660, 700, 1020, 1480], 40, fill=(70, 64, 60, 255)); d.rect([720, 1180, 960, 1320], fill=(30, 20, 14, 255)); d.rect([740, 1200, 940, 1300], fill=(255, 120, 40, 255))
    lay_glow(im, 840, 1250, 520, (255, 120, 50), 170, 1.4)
    for x in (700, 820, 940): d.rect([x, 300, x + 40, 700], fill=(80, 70, 64, 255))
    d.rect([0, 260, W, 300], fill=(70, 62, 56, 255))
    d.rect([90, 560, 480, 980], fill=(110, 80, 50, 255)); d.rect([110, 580, 460, 960], fill=(130, 96, 60, 255))     # key board
    for i in range(13):
        r, c = divmod(i, 5); x = 150 + c * 70; y = 640 + r * 110
        d.ell([x - 6, y - 6, x + 6, y + 6], fill=(60, 50, 40, 255)); d.line([(x, y), (x, y + 40)], (190, 170, 110, 255), 4); d.rect([x - 8, y + 40, x + 8, y + 70], fill=(200, 180, 120, 255))
        d.rect([x - 22, y + 74, x + 22, y + 96], fill=((236, 226, 200, 255) if i < 12 else (30, 24, 20, 255)))
        if i < 12: d.text((x, y + 85), str(i + 1), F('bold', 18), (60, 40, 30, 255))
    lay_glow(im, 300, 760, 260, (255, 180, 100), 60)
    im.alpha_composite(fog_layer(200, 1500, (200, 170, 150), 40, 6))
    save('boiler', im, vign=0.6)

def s_kids_room():
    im = grad([(0, (74, 84, 96)), (1, (34, 38, 44))]); d = D(im)
    d.rect([0, 1460, W, H], fill=(70, 60, 54, 255))
    d.rect([80, 1150, 820, 1420], fill=(60, 90, 140, 255)); d.rect([80, 1060, 200, 1420], fill=(80, 60, 50, 255)); d.rrect([110, 1090, 340, 1160], 30, fill=(230, 230, 236, 255))
    d.rect([60, 1420, 840, 1460], fill=(60, 48, 40, 255))
    # pencil drawing on the wall
    x0, y0 = 360, 380
    d.rect([x0, y0 + 60, x0 + 220, y0 + 600], outline=(60, 60, 66, 255), width=4)
    for f in range(12):
        for c in range(3): d.rect([x0 + 20 + c * 66, y0 + 560 - f * 42, x0 + 56 + c * 66, y0 + 590 - f * 42], outline=(80, 80, 86, 255), width=2)
    d.rect([x0, y0, x0 + 220, y0 + 60], fill=(16, 16, 18, 255))
    for k in range(10): d.line([(x0 + 10 + k * 20, y0 + 4), (x0 + k * 20 - 10, y0 + 56)], (50, 50, 54, 255), 3)
    d.rect([760, 300, 1020, 760], fill=(20, 28, 48, 255)); d.rect([885, 300, 895, 760], fill=(74, 84, 96, 255))
    for x, c in ((900, (200, 60, 60)), (960, (60, 160, 90))): d.ell([x - 30, 1380, x + 30, 1440], fill=c + (255,))
    save('kids_room', im, vign=0.55)

if __name__ == '__main__':
    jobs = {'ext': s_ext, 'key': s_key, 'living': s_living, 'hall': s_hall, 'hall_night': lambda: s_hall(True), 'panel': s_panel, 'void': s_void, 'door_in': s_door_in, 'kitchen_night': s_kitchen_night, 'bedroom': s_bedroom, 'cabin': s_cabin, 'boiler': s_boiler, 'kids_room': s_kids_room}
    for k in (sys.argv[1:] or jobs): jobs[k]()
