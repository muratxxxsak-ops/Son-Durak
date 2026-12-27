"""Gradual change blindness "One thing is slowly changing" (27 Dec 2026, new eye/attention format).
A drawn picture is on screen, one thing in it changes a little every frame while the timer runs. What is it?
Reveal: the picture flips between BEFORE and NOW with a ring around the thing that changed.
Every scene is drawn here with PIL (no outside artwork). levels_mode only.
spec: hook_big, hook_say, seed, rounds[{label, task, say, scene, time}], bonus_text. Scenes and answers live in SCENES."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_back, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, shake, level_pop, strip_on
from formats.where import Pen, blob, GX0, GX1, GY0, GY1, BW, BH, K, INK

def rect(p, x0, y0, x1, y1, fill, w=8, r=0):
    p.d.rounded_rectangle([v * K for v in (x0, y0, x1, y1)], radius=r * K, fill=fill, outline=INK if w else None, width=w * K)

def cloud(p, x, y, s, col=(255, 255, 255)):
    for dx, dy, r in ((-70, 10, 42), (0, -14, 62), (72, 8, 46)): p.el(x + dx * s, y + dy * s, r * s, r * s, col, 0)
    rect(p, x - 112 * s, y + 6 * s, x + 118 * s, y + 54 * s, col, 0, 24 * s)

def tree(p, x, y, s, col=(74, 170, 84)):
    rect(p, x - 16 * s, y - 130 * s, x + 16 * s, y, (140, 92, 56)); p.el(x, y - 210 * s, 88 * s, 108 * s, col, 8)
    p.el(x - 26 * s, y - 244 * s, 20 * s, 26 * s, mix(col, (255, 255, 255), .35), 0)

def house(p, x, w, y, h, wall, roof, door):
    rect(p, x + w * .68, y - h - 150, x + w * .82, y - h - 30, (176, 96, 80)); rect(p, x, y - h, x + w, y, wall)
    p.poly([(x - 24, y - h), (x + w + 24, y - h), (x + w / 2, y - h - 165)], roof, 8)
    rect(p, x + w * .56, y - 160, x + w * .86, y, door); p.el(x + w * .62, y - 78, 7, 7, (255, 220, 90), 0)
    rect(p, x + w * .12, y - 150, x + w * .44, y - 66, (190, 232, 255)); p.line([(x + w * .28, y - 146), (x + w * .28, y - 70)], INK, 6)
    if h > 250:
        for q in (.14, .56): rect(p, x + w * q, y - h + 24, x + w * (q + .3), y - h + 92, (190, 232, 255))

def street(p, k):
    rect(p, 0, 0, BW, BH, (168, 220, 250), 0); p.el(820, 130, 72, 72, (255, 214, 70), 8); cloud(p, 200, 130, 1.0); cloud(p, 560, 210, .75)
    p.el(200, 860, 460, 260, (150, 212, 120), 0); p.el(800, 880, 440, 240, (134, 200, 108), 0); rect(p, 0, 790, BW, BH, (120, 190, 100), 0)
    house(p, 50, 236, 800, 270, (255, 226, 170), (214, 84, 70), (70, 120, 190)); house(p, 366, 226, 800, 210, (206, 226, 255), (92, 104, 176), (232, 150, 60)); house(p, 676, 236, 800, 290, (255, 206, 214), (120, 84, 150), (84, 160, 110))
    tree(p, 322, 838, .72); tree(p, 640, 842, .8, (96, 186, 96))
    rect(p, 0, 850, BW, 1060, (104, 108, 124), 0); p.line([(-9, 850), (BW + 9, 850)], INK, 7); p.line([(-9, 1060), (BW + 9, 1060)], INK, 7)
    for x in range(30, BW, 170): rect(p, x, 946, x + 90, 962, (250, 240, 200), 0)
    c = mix((228, 48, 54), (46, 110, 232), k)
    p.poly([(330, 900), (372, 822), (536, 822), (596, 900)], c, 9)
    p.poly([(362, 894), (388, 840), (446, 840), (446, 894)], (210, 240, 255), 6); p.poly([(464, 894), (464, 840), (526, 840), (562, 894)], (210, 240, 255), 6)
    rect(p, 270, 894, 668, 986, c, 9, 30); p.el(650, 928, 14, 16, (255, 236, 130), 5)
    for x in (360, 576): p.el(x, 990, 46, 46, (44, 44, 54), 8); p.el(x, 990, 18, 18, (214, 218, 228), 0)

def beach(p, k):
    rect(p, 0, 0, BW, BH, (150, 218, 250), 0); p.el(150, 140, 78, 78, (255, 216, 74), 8); cloud(p, 430, 120, .9); cloud(p, 800, 210, 1.0)
    for x, y in ((330, 260), (400, 300), (620, 270)): p.line([(x - 26, y - 14), (x, y), (x + 26, y - 14)], INK, 6)
    rect(p, 0, 430, BW, 760, (44, 150, 210), 0); rect(p, 0, 430, BW, 520, (32, 128, 196), 0)
    for x, y in ((90, 560), (380, 640), (560, 540), (830, 620), (200, 690), (690, 700)): p.line([(x - 40, y), (x - 14, y - 10), (x + 14, y), (x + 40, y - 10)], (170, 220, 245), 7)
    # palm island
    p.el(790, 520, 130, 40, (246, 216, 140), 7); p.line([(790, 500), (806, 420), (796, 350)], INK, 32); p.line([(790, 500), (806, 420), (796, 350)], (160, 108, 62), 18)
    for a in (-2.7, -2.1, -.9, -.4, .25, 2.9): p.poly(blob(796 + 62 * math.cos(a), 348 + 52 * math.sin(a), 70, 19, a), (70, 170, 90), 6)
    p.poly([(0, 745), (240, 770), (520, 740), (760, 772), (BW, 748), (BW, BH), (0, BH)], (250, 220, 150), 0)
    # sandcastle, ball, umbrella, towel, bucket, starfish
    for x, w, h in ((560, 90, 150), (720, 90, 150), (640, 100, 220)):
        rect(p, x - w / 2, 960 - h, x + w / 2, 960, (232, 188, 108), 8)
        for q in (-.5, -.12, .26): rect(p, x + w * q, 960 - h - 24, x + w * (q + .24), 960 - h + 4, (232, 188, 108), 6)
    rect(p, 616, 890, 664, 960, (150, 108, 60), 6, 18); p.line([(640, 716), (640, 640)], INK, 7); p.poly([(642, 642), (706, 664), (642, 688)], (232, 60, 80), 6)
    p.poly([(70, 1010), (330, 980), (380, 1070), (110, 1104)], (250, 120, 130), 8); p.poly([(142, 1001), (196, 995), (244, 1087), (186, 1094)], (255, 244, 230), 0)
    p.line([(230, 1000), (200, 700)], INK, 20); p.line([(230, 1000), (200, 700)], (240, 240, 240), 9)
    p.d.pieslice([v * K for v in (20, 600, 380, 900)], 176, 356, fill=(255, 150, 50), outline=INK, width=8 * K)
    p.d.pieslice([v * K for v in (110, 604, 290, 896)], 176, 356, fill=(255, 240, 210), outline=INK, width=6 * K)
    p.el(850, 1010, 62, 62, (255, 255, 255), 8); p.d.pieslice([v * K for v in (794, 954, 906, 1066)], 200, 290, fill=(60, 130, 240)); p.d.pieslice([v * K for v in (794, 954, 906, 1066)], 20, 110, fill=(240, 70, 80))
    p.poly([(470, 1010), (550, 1010), (536, 1086), (484, 1086)], (90, 200, 190), 7); p.d.arc([v * K for v in (472, 962, 548, 1050)], 180, 360, fill=INK, width=6 * K)
    # the sailboat (k = 0 only; setup blends it away)
    if k < .5:
        p.poly([(390, 540), (580, 540), (548, 594), (424, 594)], (200, 70, 60), 8); p.line([(484, 540), (484, 350)], INK, 9)
        p.poly([(498, 364), (498, 522), (590, 522)], (255, 255, 255), 7); p.poly([(470, 392), (470, 522), (404, 522)], (255, 226, 120), 7)

def donut(p, x, y, col):
    p.el(x, y, 92, 88, (226, 164, 96), 9); p.poly([(x + (78 + 5 * math.sin(7 * a)) * math.cos(a), y - 4 + (72 + 5 * math.sin(7 * a)) * math.sin(a)) for a in [math.pi * q / 40 for q in range(80)]], col, 0)
    for q in range(9): a = q * .7 + .2; u = 54 + 8 * (q % 2); p.line([(x + u * math.cos(a), y + u * .92 * math.sin(a)), (x + (u + 9) * math.cos(a + .2), y + (u + 9) * .92 * math.sin(a + .2))], ((255, 255, 255), (255, 220, 80), (80, 60, 110))[q % 3], 8)
    p.el(x, y - 2, 28, 26, (255, 240, 214), 8)

def cupcake(p, x, y, col, wrap):
    p.poly([(x - 70, y), (x + 70, y), (x + 50, y + 92), (x - 50, y + 92)], wrap, 8)
    for q in (-28, 0, 28): p.line([(x + q * 1.2, y + 10), (x + q * .9, y + 82)], mix(wrap, (0, 0, 0), .25), 6)
    p.el(x, y - 10, 88, 42, col, 8); p.el(x, y - 48, 62, 38, col, 8); p.el(x, y - 80, 34, 26, col, 8); p.el(x, y - 106, 17, 17, (226, 40, 60), 6)

def jar(p, x, y, col, seed):
    rect(p, x - 72, y - 70, x + 72, y + 92, (232, 246, 252), 9, 22); rect(p, x - 56, y - 104, x + 56, y - 64, (250, 190, 70), 8, 8)
    r = random.Random(seed)
    for a in range(4):
        for b in range(3): p.el(x - 45 + a * 30, y + 70 - b * 36, 15, 15, mix(col, (255, 255, 255), .12 * r.randint(0, 3)), 4)

def ice(p, x, y, col):
    p.poly([(x - 52, y + 4), (x + 52, y + 4), (x, y + 98)], (232, 176, 104), 8); p.line([(x - 26, y + 14), (x + 14, y + 66)], (190, 128, 64), 6); p.line([(x + 26, y + 14), (x - 14, y + 66)], (190, 128, 64), 6)
    p.el(x, y - 36, 66, 62, col, 9); p.el(x - 22, y - 58, 13, 13, mix(col, (255, 255, 255), .6), 0)

def shelf(p, k):
    rect(p, 0, 0, BW, BH, (255, 236, 214), 0)
    for x in range(0, BW, 120): rect(p, x, 0, x + 60, BH, (255, 228, 200), 0)
    pink, choc, mint, van, blue = (255, 140, 180), (120, 72, 50), (140, 220, 180), (255, 240, 200), (130, 180, 250)
    ch = mix((255, 140, 180), (255, 196, 60), k)
    rows = [[(donut, choc), (cupcake, pink, (90, 140, 230)), (jar, (230, 70, 90), 1), (ice, mint)],
            [(ice, pink), (jar, (90, 160, 240), 2), (donut, mint), (cupcake, van, (230, 110, 90))],
            [(cupcake, choc, (240, 180, 60)), (donut, ch), (ice, van), (jar, (120, 200, 90), 3)],
            [(jar, (250, 150, 50), 4), (ice, choc), (cupcake, blue, (180, 110, 200)), (donut, van)]]
    for j, row in enumerate(rows):
        y = 250 + j * 268; rect(p, -12, y, BW + 12, y + 28, (176, 112, 66), 7)
        for i, it in enumerate(row):
            off = dict(donut=-92, cupcake=-96, jar=-96, ice=-102)[it[0].__name__]; it[0](p, 128 + i * 235, y + off, *it[1:])

TOWERS = [(16, 104, 420), (130, 120, 610), (262, 100, 360), (374, 130, 520), (516, 104, 700), (632, 120, 440), (764, 90, 570), (866, 84, 330)]
GROW = 3       # index of the tower that grows
LIT = []
def city(p, k):
    for q in range(16): rect(p, 0, q * 72, BW, q * 72 + 73, mix((18, 20, 62), (96, 60, 130), q / 15), 0)
    r = random.Random(77)
    for q in range(46): p.el(r.uniform(10, BW - 10), r.uniform(10, 420), 3, 3, (255, 255, 235), 0)
    p.el(800, 140, 78, 78, (255, 240, 190), 0); p.el(772, 124, 15, 15, (232, 212, 156), 0); p.el(824, 164, 20, 20, (232, 212, 156), 0)
    cols = [(62, 80, 150), (92, 66, 140), (50, 104, 140), (120, 74, 130), (58, 70, 128), (84, 96, 168), (110, 66, 112), (56, 96, 120)]
    LIT.clear(); g = 1010
    for i, (x, w, h) in enumerate(TOWERS):
        hh = h + (150 * k if i == GROW else 0); rect(p, x, g - hh, x + w, g + 10, cols[i], 7)
        if i in (1, 4): p.line([(x + w / 2, g - hh), (x + w / 2, g - hh - 70)], INK, 9); p.el(x + w / 2, g - hh - 74, 10, 10, (255, 70, 80), 0)
        if i == 6: p.poly([(x - 4, g - hh), (x + w + 4, g - hh), (x + w / 2, g - hh - 66)], cols[i], 7)
        n = 2 if w < 110 else 3; cw = w / n; up = hh - h      # the growing tower lifts its windows too, dark rows rise from behind the street
        for j in range(-2 if i == GROW else 0, int((h - 60) // 78)):
            for c in range(n):
                lit = j >= 0 and r.random() < .27
                if lit: LIT.append((i, j, c))
                rect(p, x + cw * (c + .5) - 13, g - 90 - j * 78 - up, x + cw * (c + .5) + 13, g - 54 - j * 78 - up, (255, 216, 92) if lit else mix(cols[i], (0, 0, 0), .42), 0, 4)
    rect(p, 0, g, BW, BH, (34, 34, 52), 0); p.line([(-9, g), (BW + 9, g)], INK, 7)
    for x in range(20, BW, 150): rect(p, x, 1062, x + 80, 1074, (240, 220, 140), 0)

# geom: redraw every frame (movement); otherwise the two end pictures are blended. ring = cx, cy, rx, ry
SCENES = {
    'street': dict(fn=street, win='THE CAR!', fact='It went from red to blue', ring=(469, 920, 230, 130)),
    'beach': dict(fn=beach, win='THE BOAT IS GONE!', fact='The sailboat slowly faded away', ring=(490, 470, 140, 150)),
    'shelf': dict(fn=shelf, win='THIS DONUT!', fact='The pink icing turned yellow', ring=(363, 694, 124, 122)),
    'city': dict(fn=city, win='THIS TOWER GREW!', fact='It kept getting taller the whole time', ring=(439, 420, 110, 150), geom=True),
}

def pic(sc, k):
    p = Pen((255, 255, 255)); SCENES[sc]['fn'](p, k); return p.done()

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=SCENES[rd['scene']]['win'].capitalize(), delay=0.1, min=2.6 if i == n - 1 else 1.8, pad=0.1))
    return segs

def setup(ctx):
    ctx.pics = [(pic(rd['scene'], 0.0), pic(rd['scene'], 1.0)) for rd in ctx.spec['rounds']]
    print('slowchange answers', [SCENES[r['scene']]['win'] for r in ctx.spec['rounds']], '| lit windows in city:', len(LIT))

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.7))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out.append((s['start'], 'ding', 0.9))
    return out

FLIP = 0.5     # seconds per BEFORE / NOW picture
def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; sc = SCENES[rd['scene']]
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im); T = s['end'] - s['start']; rev = s['kind'] == 'reveal'; a, b = ctx.pics[ri]
    now = int(lt / FLIP) % 2 == 1
    if rev: x = (b if now else a).copy()
    else:
        k = clamp01((lt - 0.3) / (T - 0.5)); x = pic(rd['scene'], k) if sc.get('geom') else Image.blend(a, b, k)
    if rev:
        bd = ImageDraw.Draw(x); cx, cy, rx, ry = sc['ring']; q = 1 + .5 * math.exp(-lt * 9) + .03 * math.sin(t * 10); rx *= q; ry *= q
        bd.ellipse((cx - rx - 6, cy - ry - 6, cx + rx + 6, cy + ry + 6), outline=(255, 255, 255), width=26); bd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(230, 20, 60), width=14)
        bd.rounded_rectangle((BW / 2 - 150, 24, BW / 2 + 150, 114), radius=45, fill=(20, 160, 75) if now else (24, 20, 44), outline=(255, 255, 255), width=6)
        bd.text((BW / 2, 69), 'NOW' if now else 'BEFORE', font=font('archivo', 54), fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=(20, 160, 75) if rev else pal['acc']); im.paste(x, (GX0, GY0))
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (sc['win'], 1 + .18 * math.exp(-lt * 7)) if rev else (spec['hook_big'] if ri == 0 else 'WHAT IS CHANGING?', level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=900); d = ImageDraw.Draw(im)
    if not rev:
        rem = T - lt; hot = rem < 1.2; ox, oy = shake(t, 5 if hot else 0); cx, cy = W / 2 + ox, 1652 + oy
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, (255, 60, 60) if hot else pal['acc'], mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
    else:
        d.text((W / 2, 1640), sc['fact'], font=font('archivo', 46), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    return im
