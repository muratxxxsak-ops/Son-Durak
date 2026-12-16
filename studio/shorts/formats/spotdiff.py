"""Spot the difference (16 Dec 2026, new eye/attention format).
Two procedurally drawn 'toy shelf' panels (top = original, bottom = copy with N changes).
Viewer gets a countdown, then each difference is circled on both panels with a ding + counter.
spec: hook_big, hook, hook_say, rounds[{label, task, say, cols, rows, diffs:[color|missing|shape|size|extra], time, found_say}],
      outro_big, outro, outro_say, seed. All differences come from the seed (nothing hand-placed)."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, shake

PX0, PX1 = 80, W - 80
PANELS = ((300, 870), (900, 1470))      # y-ranges of top / bottom panel
PW, PH = PX1 - PX0, PANELS[0][1] - PANELS[0][0]
SHAPES = ['circle', 'square', 'triangle', 'star', 'diamond', 'heart', 'hexagon']
COLORS = [(239, 71, 111), (255, 159, 28), (255, 209, 102), (6, 214, 160), (17, 138, 178), (131, 56, 236), (255, 102, 196), (58, 134, 255)]
# subtle swaps for hard rounds: each colour -> a close neighbour
NEAR = {0: 6, 1: 2, 2: 1, 3: 4, 4: 7, 5: 7, 6: 0, 7: 4}
NEAR_SHAPE = {'circle': 'hexagon', 'hexagon': 'circle', 'square': 'diamond', 'diamond': 'square', 'star': 'heart', 'heart': 'circle', 'triangle': 'diamond'}
INK = (30, 30, 40)

def build(spec):
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.4, pad=0.3)]
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='intro', ri=i, say=rd['say'], min=1.3, pad=0.15))
        segs.append(dict(kind='timer', ri=i, min=float(rd.get('time', 7)), pad=0))
        segs.append(dict(kind='found', ri=i, say=rd.get('found_say', spec.get('found_say', 'Here they are!')), min=0.75 * len(rd['diffs']) + 1.1, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.6, pad=0.7))
    return segs

def poly(cx, cy, r, n, rot=0.0, inner=None):
    pts = []
    k = n * 2 if inner else n
    for i in range(k):
        a = rot - math.pi / 2 + 2 * math.pi * i / k
        rr = r if (not inner or i % 2 == 0) else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def draw_shape(d, kind, cx, cy, r, col, rot):
    ow = max(3, int(r * 0.09))
    if kind == 'circle':
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=INK, width=ow)
    elif kind == 'square':
        d.polygon(poly(cx, cy, r * 1.05, 4, rot + math.pi / 4), fill=col, outline=INK, width=ow)
    elif kind == 'diamond':
        d.polygon(poly(cx, cy, r * 1.1, 4, rot), fill=col, outline=INK, width=ow)
    elif kind == 'triangle':
        d.polygon(poly(cx, cy + r * 0.12, r * 1.12, 3, rot), fill=col, outline=INK, width=ow)
    elif kind == 'star':
        d.polygon(poly(cx, cy, r * 1.15, 5, rot, inner=0.48), fill=col, outline=INK, width=ow)
    elif kind == 'hexagon':
        d.polygon(poly(cx, cy, r * 1.03, 6, rot), fill=col, outline=INK, width=ow)
    elif kind == 'heart':
        pts = []
        for i in range(60):
            a = 2 * math.pi * i / 60
            x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((cx + x * r / 16, cy - y * r / 16 - r * 0.05))
        d.polygon(pts, fill=col, outline=INK, width=ow)
    # little shine dot so the toys look 'glossy'
    d.ellipse((cx - r * 0.45, cy - r * 0.5, cx - r * 0.2, cy - r * 0.25), fill=mix(col, (255, 255, 255), 0.65))

def make_round(rd, r):
    cols, rows = rd['cols'], rd['rows']; cw, ch = PW / cols, PH / rows
    objs = []
    for j in range(rows):
        for i in range(cols):
            rad = min(cw, ch) * r.uniform(0.27, 0.34)
            cx = (i + 0.5) * cw + r.uniform(-0.12, 0.12) * cw; cy = (j + 0.5) * ch + r.uniform(-0.1, 0.1) * ch
            objs.append(dict(kind=r.choice(SHAPES), ci=r.randrange(len(COLORS)), x=cx, y=cy, r=rad, rot=r.uniform(-0.3, 0.3), cell=(i, j)))
    # pick difference cells: not adjacent to each other, not on the outer corners only
    picks = []; tries = 0
    while len(picks) < len(rd['diffs']) and tries < 5000:
        tries += 1; k = r.randrange(len(objs)); i, j = objs[k]['cell']
        if any(abs(i - objs[p]['cell'][0]) <= 1 and abs(j - objs[p]['cell'][1]) <= 1 for p in picks): continue
        picks.append(k)
    hard = rd.get('hard', False); diffs = []
    copy = [dict(o) for o in objs]
    for k, typ in zip(picks, rd['diffs']):
        o = copy[k]
        if typ == 'color':
            o['ci'] = NEAR[o['ci']] if hard else (o['ci'] + 3 + r.randrange(3)) % len(COLORS)
        elif typ == 'shape':
            o['kind'] = NEAR_SHAPE[o['kind']] if hard else r.choice([s for s in SHAPES if s != o['kind'] and NEAR_SHAPE.get(o['kind']) != s])
        elif typ == 'size':
            o['r'] = o['r'] * (0.68 if hard else 0.5)
        elif typ == 'missing':
            o['gone'] = True
        elif typ == 'extra':
            o['extra'] = (o['x'] + o['r'] * 0.95, o['y'] - o['r'] * 0.95, o['r'] * (0.24 if hard else 0.32))
        diffs.append(dict(k=k, type=typ, x=o['x'], y=o['y'], r=o['r'] if typ != 'size' else objs[k]['r']))
    return objs, copy, diffs

def render_panel(objs, fill):
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW - 1, PH - 1), radius=36, fill=fill)
    # shelf lines for a 'toy shelf' look
    rows = sorted({o['cell'][1] for o in objs}); ch = PH / len(rows)
    for j in rows[:-1]:
        y = (j + 1) * ch; d.line((24, y, PW - 24, y), fill=mix(fill, INK, 0.12), width=4)
    for o in objs:
        if o.get('gone'): continue
        draw_shape(d, o['kind'], o['x'], o['y'], o['r'], COLORS[o['ci']], o['rot'])
        if o.get('extra'):
            ex, ey, er = o['extra']; d.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(255, 255, 255), outline=INK, width=3)
    return im

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.rounds = []
    for rd in ctx.spec['rounds']:
        objs, copy, diffs = make_round(rd, r)
        fill = tuple(rd.get('card', (252, 248, 240)))
        ctx.rounds.append(dict(top=render_panel(objs, fill), bot=render_panel(copy, fill), diffs=diffs))

def reveal_times(s, n):
    return [s['start'] + 0.35 + 0.7 * k for k in range(n)]

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.6))
        if s['kind'] == 'intro': out.append((s['start'], 'whoosh', 0.7))
        if s['kind'] == 'timer':
            for k in range(int(round(s['end'] - s['start']))): out.append((s['start'] + k, 'tick' if k % 2 == 0 else 'tock', 0.9))
        if s['kind'] == 'found':
            for tt in reveal_times(s, len(ctx.rounds[s['ri']]['diffs'])): out.append((tt, 'ding', 0.9))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def panels(ctx, im, ri, appear=1.0, found=None, lt=0.0):
    rd = ctx.rounds[ri]
    for p, (y0, y1) in enumerate(PANELS):
        card(im, (PX0, y0, PX1, y1), (255, 255, 255), 36)
        pim = rd['top'] if p == 0 else rd['bot']
        if appear < 1:
            dy = (1 - ease_out(appear)) * (220 if p else -220)
            scaled_paste(im, pim, W / 2, (y0 + y1) / 2 + dy, 1.0, maxw=None)
        else:
            im.paste(pim, (PX0, y0), pim)
    d = ImageDraw.Draw(im)
    # A / B tags
    for p, (y0, y1) in enumerate(PANELS):
        d.rounded_rectangle((PX0 + 14, y0 + 14, PX0 + 74, y0 + 64), radius=14, fill=INK)
        d.text((PX0 + 44, y0 + 39), 'AB'[p], font=font('anton', 38), fill=(255, 255, 255), anchor='mm')
    if found is not None:
        for k, df in enumerate(rd['diffs']):
            a = clamp01((lt - found[k]) / 0.35)
            if a <= 0: continue
            R = df['r'] * (1.45 + 2.2 * (1 - ease_out(a)))
            for (y0, y1) in PANELS:
                cx, cy = PX0 + df['x'], y0 + df['y']
                d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255), width=16)
                d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(230, 30, 50), width=10)
    return d

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'blobs')); d = ImageDraw.Draw(im)
    n_d = len(spec['rounds'][0]['diffs'])
    if s['kind'] == 'hook':
        a = 0.9 + 0.1 * ease_back(lt / 0.45)
        panels(ctx, im, 0)
        sp = text_sprite(spec.get('hook_big', 'SPOT 3 DIFFERENCES'), 'anton', 150, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2 + 40, 200, a, maxw=800)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'archivo', W / 2, 1690, 940, 260, pal['fg'], start=70, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    if s['kind'] == 'outro':
        a = ease_back(lt / 0.45)
        sp = text_sprite(spec.get('outro_big', '?/6'), 'anton', 280, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 700, a)
        text_block(d, spec['outro'], 'archivo', W / 2, 1120, 920, 420, pal['fg'], start=90, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    ri = s['ri']; rd = spec['rounds'][ri]; n = len(spec['rounds'])
    progress(d, ctx, ri, n, y=150, w=520)
    d.text((W / 2 + 40, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    if s['kind'] == 'intro':
        panels(ctx, im, ri, appear=clamp01(lt / 0.6))
    elif s['kind'] == 'timer':
        panels(ctx, im, ri); d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt; ox, oy = shake(t, 5 if rem < 1.5 else 0)
        ring_timer(d, W / 2 + ox, 1660 + oy, 100, rem / T, pal['acc'] if rem > 1.5 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.4), 18, int(math.ceil(rem)), fill=pal['fg'])
    else:
        rt = [x - s['start'] for x in reveal_times(s, len(rd['diffs']))]
        d = panels(ctx, im, ri, found=rt, lt=lt)
        got = sum(1 for x in rt if lt >= x)
        sp = text_sprite(f'{got}/{len(rd["diffs"])}', 'anton', 150, pal['acc'], 10, auto_stroke(pal['acc']))
        scaled_paste(im, sp, W / 2, 1640, 1.0 + 0.15 * math.exp(-max(0, lt - (rt[got - 1] if got else 0)) * 6) if got else 0.9, maxw=None)
        caption(ctx, im, t, cy=1800, size=66, fill=pal['fg'], hi=pal['acc'])
    return im
