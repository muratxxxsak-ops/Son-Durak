"""Your map is lying (2 Jan 2027, new eye/attention format with a fact reward): two places drawn exactly as on a flat Mercator web map.
Question: which one is bigger? Reveal: the real outlines morph from Mercator to an equal-area projection at ONE common scale, so the
polar giants visibly shrink. Outlines: brand/geo.json (Natural Earth, public domain). Nothing is faked: both shapes of a level always
share one scale, in the question (Mercator, scale at the equator) and in the answer (Lambert azimuthal equal-area).
kind 'moon' is the last level: a place against the Moon, true widths in km. levels_mode only.
spec: hook_big, hook_say, rounds[{label, task, say, time, a, b, side, find, names, km, win (0/1), answer, found_say, fact, moon}], bonus_text."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_in_out, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, level_headline, level_pop, strip_on
from formats import space

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
BW, BH = GX1 - GX0, GY1 - GY0
Z, R, MOON_KM = 2, 6371.0088, 3474.8
INK = (34, 30, 52); COL = ((46, 104, 232), (255, 122, 24))
AREA = (24, 84, BW - 24, BH - 24)            # free part of the board
GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'geo.json')))

def project(name):
    """[(mercator km, equal-area km)] per outline, both centred on their own bounding box"""
    rings = [np.radians(np.array(r)) for r in GEO[name]]; al = np.concatenate(rings)
    l0 = (al[:, 0].min() + al[:, 0].max()) / 2; f0 = (al[:, 1].min() + al[:, 1].max()) / 2; out = []
    for r in rings:
        l, f = r[:, 0], r[:, 1]; m = np.stack([R * l, -R * np.log(np.tan(math.pi / 4 + f / 2))], 1)
        k = np.sqrt(2 / (1 + math.sin(f0) * np.sin(f) + math.cos(f0) * np.cos(f) * np.cos(l - l0)))
        e = np.stack([R * k * np.cos(f) * np.sin(l - l0), -R * k * (math.cos(f0) * np.sin(f) - math.sin(f0) * np.cos(f) * np.cos(l - l0))], 1); out.append([m, e])
    size = []
    for j in (0, 1):
        al = np.concatenate([o[j] for o in out]); lo, hi = al.min(0), al.max(0); size.append(hi - lo)
        for o in out: o[j] = o[j] - (lo + hi) / 2
    return out, size

def shoelace(rings):
    return sum(abs(np.sum(r[:, 0] * np.roll(r[:, 1], -1) - r[:, 1] * np.roll(r[:, 0], -1))) / 2 for r in rings)

def fit(sa, sb, side):
    """one common scale (px per km) and the two centres; a 96 px band under each shape is kept for its name"""
    x0, y0, x1, y1 = AREA; w, h = x1 - x0, y1 - y0
    if side:
        s = min((w - 40) / (sa[0] + sb[0]), (h - 130) / max(sa[1], sb[1])); g = (w - s * (sa[0] + sb[0])) / 3; cy = y0 + (h - 96) / 2
        return s, [(x0 + g + s * sa[0] / 2, cy), (x1 - g - s * sb[0] / 2, cy)]
    s = min((w - 10) / max(sa[0], sb[0]), (h - 250) / (sa[1] + sb[1])); g = (h - 192 - s * (sa[1] + sb[1])) / 3
    return s, [(BW / 2, y0 + g + s * sa[1] / 2), (BW / 2, y0 + 2 * g + 96 + s * sa[1] + s * sb[1] / 2)]

def setup(ctx):
    ctx.lv = []
    for rd in ctx.spec['rounds']:
        L = dict(shapes=[project(rd['a'])] + ([] if rd.get('moon') else [project(rd['b'])]))
        if not rd.get('moon'):
            (pa, sa), (pb, sb) = L['shapes']; side = rd.get('side', False); L['q'] = fit(sa[0], sb[0], side); L['r'] = fit(sa[1], sb[1], side)
            print('truesize', rd['a'], 'vs', rd['b'], '| drawn M km2', [round(shoelace([o[1] for o in p]) / 1e6, 2) for p in (pa, pb)], '| on the map', [round(shoelace([o[0] for o in p]) / 1e6, 1) for p in (pa, pb)])
        else: print('truesize', rd['a'], 'width km', round(L['shapes'][0][1][1][0]), 'moon', MOON_KM)
        ctx.lv.append(L)

def shape(d, rings, m, s, c, col):
    """m = 0 mercator .. 1 equal-area"""
    P = [[(float(x) * s * Z + c[0] * Z, float(y) * s * Z + c[1] * Z) for x, y in a * (1 - m) + b * m] for a, b in rings]
    for p in P: d.line(p + p[:2], fill=INK, width=8 * Z, joint='curve')
    for p in P: d.polygon(p, fill=col); d.line(p + p[:1], fill=col, width=2)

def label(d, x, y, t, col, size=50):
    f = font('anton', size * Z); w = d.textlength(t, font=f) / 2 + 22 * Z; x = min(max(x * Z, w + 12 * Z), BW * Z - w - 12 * Z); h = size * .72 * Z
    d.rounded_rectangle((x - w, y * Z - h, x + w, y * Z + h), h, fill=(255, 255, 255), outline=col, width=5 * Z); d.text((x, y * Z), t, font=f, fill=INK, anchor='mm')

_c = {}
def board(ctx, ri, p):
    """p = 0 question, 0..1 reveal"""
    k = (ri, p)
    if p in (0, 1) and k in _c: return _c[k]
    rd = ctx.spec['rounds'][ri]; L = ctx.lv[ri]; cd = tuple(rd.get('card', (206, 232, 246))); m = ease_in_out(p); im = Image.new('RGB', (BW * Z, BH * Z), cd); d = ImageDraw.Draw(im)
    for j in range(1, 8): d.line((BW * Z * j / 8, 0, BW * Z * j / 8, BH * Z), fill=mix(cd, (255, 255, 255), .55), width=2 * Z); d.line((0, BH * Z * j / 8, BW * Z, BH * Z * j / 8), fill=mix(cd, (255, 255, 255), .55), width=2 * Z)
    num = [f' · {v}' if p > .6 else '' for v in rd['km']]
    if rd.get('moon'):
        rings, (_, e) = L['shapes'][0]; q = 520; s = (q + (700 - q) * m) / e[0]; mr = (q + (MOON_KM * 700 / e[0] - q) * m) / 2; cy = (AREA[1] + 330, 705)
        ms = space.sprite('moon', False, 960); z = mr * 2 * 480 / 416; mi = ms.resize((int(z * Z), int(z * Z)), Image.LANCZOS); im.paste(mi, (int((BW / 2 - z / 2) * Z), int((cy[0] - z / 2) * Z)), mi)
        shape(d, rings, 1, s, (BW / 2, cy[1]), COL[1]); ty = (0, BH - 50)
        if p > .8:
            for v in (-1, 1):
                x = (BW / 2 + v * mr) * Z
                for y in range(int(cy[0]), 1000, 26): d.line((x, y * Z, x, (y + 14) * Z), fill=(230, 30, 50), width=6 * Z)
        label(d, BW / 2, 52, rd['names'][0] + (num[0] or ' (not to scale)' * (p < .5)), COL[0]); label(d, BW / 2, ty[1], rd['names'][1] + num[1], COL[1])
        for x, y, t in ((BW / 2, cy[0] - 130, 'A'), (BW / 2, cy[1], 'B')): d.text((x * Z, y * Z), t, font=font('anton', 110 * Z), fill=(255, 255, 255), anchor='mm', stroke_width=8 * Z, stroke_fill=INK)
    else:
        (sq, cq), (sr, cr) = L['q'], L['r']; s = sq + (sr - sq) * m
        for i, (rings, sz) in enumerate(L['shapes']):
            c = [cq[i][j] + (cr[i][j] - cq[i][j]) * m for j in (0, 1)]; hh = (sz[0][1] * (1 - m) + sz[1][1] * m) * s / 2
            shape(d, rings, m, s, c, COL[i]); dx, dy = rd.get('ab', [[0, 0], [0, 0]])[i]
            d.text(((c[0] + dx * (1 - .35 * m)) * Z, (c[1] + dy * (1 - .5 * m)) * Z), 'AB'[i], font=font('anton', 96 * Z), fill=(255, 255, 255), anchor='mm', stroke_width=8 * Z, stroke_fill=INK)
            label(d, c[0], c[1] + hh + 52, rd['names'][i] + num[i], COL[i], 42 if rd.get('side') else 50)
    tag = ('NOT TO SCALE' if rd.get('moon') else 'ON YOUR MAP') if p < .5 else 'REAL SIZE'
    if not rd.get('moon'): label(d, BW / 2, 48, tag, (230, 30, 50), 44)
    im = im.resize((BW, BH), Image.LANCZOS)
    if p in (0, 1): _c[k] = im
    return im

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd.get('found_say'), delay=0.1, min=2.9 if i == n - 1 else 2.2, pad=0.15))
    return segs

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.6))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out += [(s['start'], 'ding', 0.9), (s['start'] + .1, 'swoosh_up', 0.8)]
    return out

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; rev = s['kind'] == 'reveal'
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im)
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=tuple(rd.get('card', (206, 232, 246))), outline=pal['acc'], width=7)
    im.paste(board(ctx, ri, max(.001, clamp01(lt / 1.1)) if rev else 0), (GX0, GY0)); d = ImageDraw.Draw(im)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (rd['answer'], 1 + .18 * math.exp(-lt * 7)) if rev else (level_headline(spec, ri, rd.get('find', 'WHICH IS BIGGER?')), level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=860); d = ImageDraw.Draw(im)
    if rev:
        d.rounded_rectangle((60, 1578, W - 60, 1706), radius=36, fill=(255, 255, 255), outline=pal['acc'], width=6)
        d.text((W / 2, 1610), spec.get('fact_label', 'WHY?'), font=font('archivo', 30), fill=(200, 30, 60), anchor='mm')
        size = 62
        while d.textlength(rd['fact'], font=font('anton', size)) > W - 180: size -= 2
        d.text((W / 2, 1662), rd['fact'], font=font('anton', size), fill=(20, 20, 40), anchor='mm')
    else:
        T = s['end'] - s['start']; rem = T - lt; cx, cy = W / 2, 1652
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
        if not strip_on(ctx, t) and not (t < 5.1 and spec.get('prev_bonus')): d.text((W / 2, 1785), 'A or B?', font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    return im
