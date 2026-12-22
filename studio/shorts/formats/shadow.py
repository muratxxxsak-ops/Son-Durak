"""Find the right shadow (20 Dec 2026, new eye/attention format).
A colorful block toy is shown on top; below it 4 black silhouettes (A-D). Only one is the toy's real shadow.
The 3 wrong shadows are generated from the toy by ONE change each (a block removed / added / moved,
a leaf block's shape swapped, or the whole toy mirrored). Nothing is hand-picked: the toy, the changes and
the answer slot all come from the seed, and every option is checked on a rendered pixel mask so each wrong
shadow really differs from the right one (and from the other wrong ones) by a visible amount.
Reveal: wrong cards get a red X one by one and the pixels that differ glow red (pop), then the right card
turns green (ding + crunch). Outro = a BONUS puzzle whose answer is not shown (comment A/B/C/D) + "?/3".
spec: hook_big, hook, hook_say, rounds[{label, task, say, cells, mods[], thr, time?}], bonus{cells, mods, thr},
      outro_big, outro, outro_say, seed"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, level_headline, level_pop, strip_on

G = 6                     # generation grid
INK = (22, 22, 30)
LET = 'ABCD'
TOY = [(255, 80, 90), (255, 196, 40), (60, 170, 255), (90, 210, 120), (190, 110, 255), (255, 140, 60), (40, 210, 200)]
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

# ------------------------------------------------------------------ toy model
def neighbors(cells, c):
    return [(c[0] + dx, c[1] + dy) for dx, dy in DIRS if (c[0] + dx, c[1] + dy) in cells]

def leaves(cells):
    return [c for c in cells if len(neighbors(cells, c)) == 1]

def connected(cells):
    if not cells: return False
    seen = set(); st = [next(iter(cells))]
    while st:
        c = st.pop()
        if c in seen: continue
        seen.add(c); st += neighbors(cells, c)
    return len(seen) == len(cells)

def normalize(cells):
    """non-leaf cells are always squares (keeps the silhouette one piece)."""
    out = {}
    for c, k in cells.items():
        out[c] = k if len(neighbors(cells, c)) == 1 else 'sq'
    return out

def make_toy(r, n):
    for _ in range(500):
        cells = {(2, 2): 'sq'}
        while len(cells) < n:
            c = r.choice(list(cells)); dx, dy = r.choice(DIRS); nc = (c[0] + dx, c[1] + dy)
            if 0 <= nc[0] < G and 0 <= nc[1] < G - 1 and nc not in cells:
                # avoid 2x2 lumps more than once: they make blobs
                cells[nc] = 'sq'
        lf = leaves(cells)
        if len(lf) < 3: continue
        for c in r.sample(lf, min(len(lf), r.choice([2, 3]))):
            cells[c] = r.choice(['circ', 'tri', 'half'])
        xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
        if max(xs) - min(xs) < 2 or max(ys) - min(ys) < 2: continue
        return normalize(cells)
    raise RuntimeError('no toy')

def mutate(r, cells, mod):
    cells = dict(cells)
    if mod == 'mirror':
        xs = [c[0] for c in cells]; a = min(xs) + max(xs)
        return normalize({(a - x, y): k for (x, y), k in cells.items()})
    if mod == 'remove':
        lf = leaves(cells)
        if not lf: return None
        del cells[r.choice(lf)]
    elif mod == 'add':
        opts = [(c[0] + dx, c[1] + dy) for c in cells for dx, dy in DIRS]
        opts = [o for o in opts if o not in cells and -1 <= o[0] <= G and -1 <= o[1] <= G - 1]
        cells[r.choice(opts)] = r.choice(['sq', 'sq', 'circ', 'tri'])
    elif mod == 'move':
        lf = leaves(cells)
        if not lf: return None
        c = r.choice(lf); k = cells.pop(c)
        opts = [(q[0] + dx, q[1] + dy) for q in cells for dx, dy in DIRS]
        opts = [o for o in opts if o not in cells and o != c and -1 <= o[0] <= G and -1 <= o[1] <= G - 1]
        if not opts: return None
        cells[r.choice(opts)] = k
    elif mod == 'swap':
        lf = leaves(cells)
        if not lf: return None
        c = r.choice(lf); cells[c] = r.choice([k for k in ('sq', 'circ', 'tri', 'half') if k != cells[c]])
    if not connected(cells): return None
    return normalize(cells)

# ------------------------------------------------------------------ drawing a toy
def part_poly(cells, c, x0, y0, u):
    """returns ('rect'|'ellipse'|'poly'|'pie', geometry) for cell c."""
    k = cells[c]; x, y = x0 + c[0] * u, y0 + c[1] * u
    if k == 'sq': return 'rect', (x, y, x + u, y + u)
    nb = neighbors(cells, c)
    dx, dy = (nb[0][0] - c[0], nb[0][1] - c[1]) if nb else (0, 1)
    if k == 'circ':
        return 'ellipse', (x, y, x + u, y + u)
    if k == 'tri':   # base on the neighbor's side, apex pointing away
        if dx == 1:  return 'poly', [(x + u, y), (x + u, y + u), (x, y + u / 2)]
        if dx == -1: return 'poly', [(x, y), (x, y + u), (x + u, y + u / 2)]
        if dy == 1:  return 'poly', [(x, y + u), (x + u, y + u), (x + u / 2, y)]
        return 'poly', [(x, y), (x + u, y), (x + u / 2, y + u)]
    # half disc, flat side on the neighbor's side
    if dx == 1:  return 'pie', ((x, y, x + 2 * u, y + u), 90, 270)
    if dx == -1: return 'pie', ((x - u, y, x + u, y + u), 270, 90)
    if dy == 1:  return 'pie', ((x, y, x + u, y + 2 * u), 180, 360)
    return 'pie', ((x, y - u, x + u, y + u), 0, 180)

def paint(d, cells, x0, y0, u, fill_of, outline=None, width=0):
    for i, c in enumerate(sorted(cells)):
        kind, g = part_poly(cells, c, x0, y0, u)
        f = fill_of(i, c)
        if kind == 'rect': d.rectangle(g, fill=f, outline=outline, width=width)
        elif kind == 'ellipse': d.ellipse(g, fill=f, outline=outline, width=width)
        elif kind == 'poly': d.polygon(g, fill=f, outline=outline, width=width)
        else: d.pieslice(g[0], g[1], g[2], fill=f, outline=outline, width=width)

def frame_of(ref):
    """grid frame (min/max) taken from the reference toy so every option is aligned to it."""
    xs = [c[0] for c in ref]; ys = [c[1] for c in ref]
    return (min(xs) + max(xs) + 1) / 2, (min(ys) + max(ys) + 1) / 2

def origin(ref, cx, cy, u):
    fx, fy = frame_of(ref); return cx - fx * u, cy - fy * u

def mask(cells, ref, u=24, size=12):
    S = size * u; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    x0, y0 = origin(ref, S / 2, S / 2, u)
    paint(d, cells, x0, y0, u, lambda i, c: 255)
    return np.asarray(im) > 127

def diff(a, b, ref):
    ma, mb = mask(a, ref), mask(b, ref)
    return (ma ^ mb).sum() / max(1, mb.sum())

# ------------------------------------------------------------------ puzzle generation
def plan_puzzle(seed, ri, pz, prev_ans):
    r = random.Random(seed * 131 + ri * 17 + 5)
    thr = float(pz.get('thr', 0.08))
    for _ in range(3000):
        toy = make_toy(r, int(pz['cells']))
        wrong = []; tries = 0
        mods = list(pz['mods'])
        while len(wrong) < 3 and tries < 80:
            tries += 1
            m = mods[len(wrong) % len(mods)] if tries < 40 else r.choice(mods)
            v = mutate(r, toy, m)
            if v is None: continue
            if diff(v, toy, toy) < thr: continue
            if m != "mirror" and diff(v, toy, toy) > thr * 4.5: continue      # not too obvious (mirror is the classic trick)
            if any(diff(v, w, toy) < thr for w, _ in wrong): continue
            wrong.append((v, m))
        if len(wrong) < 3: continue
        choices = [a for a in range(4) if a != prev_ans]
        ans = r.choice(choices)
        opts = [w for w, _ in wrong]; r.shuffle(opts); opts.insert(ans, toy)
        return dict(toy=toy, opts=opts, answer=ans, mods=[m for _, m in wrong])
    raise RuntimeError('no puzzle')

def plans(spec):
    out = []; prev = None
    for ri, rd in enumerate(spec['rounds']):
        p = plan_puzzle(spec.get('seed', 1), ri, rd, prev); out.append(p); prev = p['answer']
    bonus = plan_puzzle(spec.get('seed', 1), 9, spec['bonus'], prev) if spec.get('bonus') else None
    return out, bonus

def reveal_offsets(spec=None):
    if spec and spec.get('levels_mode'): return [0.12 + 0.3 * k for k in range(3)], 1.12
    return [0.3 + 0.45 * k for k in range(3)], 0.3 + 0.45 * 3 + 0.1

def build_levels(spec):
    """21 Dec rules (GROWTH §B): the puzzle and the timer run from frame 0, the voice talks over them,
    no intro/outro screens; the loop starts 1 s after the last answer."""
    P, _ = plans(spec); segs = []; n = len(spec['rounds']); _, tc = reveal_offsets(spec)
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 3.0)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=f"It's {LET[P[i]['answer']]}!", delay=tc, min=tc + (1.4 if i == n - 1 else 0.95), pad=0.1))
    return segs

def build(spec):
    if spec.get('levels_mode'): return build_levels(spec)
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.25)]
    P, _ = plans(spec)
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='intro', ri=i, say=rd['say'], min=1.1, pad=0.1))
        segs.append(dict(kind='timer', ri=i, min=float(rd.get('time', 3.0)), pad=0))
        _, tc = reveal_offsets()
        segs.append(dict(kind='reveal', ri=i, say=f"It's {LET[P[i]['answer']]}!", delay=tc, min=tc + 1.1, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=3.4, pad=0.6))
    return segs

def setup(ctx):
    ctx.P, ctx.bonus = plans(ctx.spec)
    r = random.Random(ctx.spec.get('seed', 1))
    ctx.toycols = [r.sample(TOY, len(TOY)) for _ in range(len(ctx.P) + 1)]

# ------------------------------------------------------------------ layout
TOY_BOX = (230, 380, 850, 850)
OPT_BOX = [(70, 900, 525, 1265), (555, 900, 1010, 1265), (70, 1295, 525, 1660), (555, 1295, 1010, 1660)]

def draw_toy(ctx, im, toy, cols, a=1.0):
    card(im, TOY_BOX, (250, 250, 250), radius=44)
    d = ImageDraw.Draw(im)
    u = 78; cx = (TOY_BOX[0] + TOY_BOX[2]) / 2; cy = (TOY_BOX[1] + TOY_BOX[3]) / 2
    x0, y0 = origin(toy, cx, cy, u)
    paint(d, toy, x0, y0, u, lambda i, c: cols[i % len(cols)], outline=INK, width=6)
    # little floor shadow under the toy
    return d

def draw_options(ctx, im, p, states=None, lt=0.0):
    """states: per option None | ('wrong', t0) | ('right', t0)"""
    d = ImageDraw.Draw(im); toy = p['toy']; u = 54
    for k, box in enumerate(OPT_BOX):
        stt = states[k] if states else None
        fill = (238, 238, 242)
        if stt and stt[0] == 'right' and lt >= stt[1]: fill = (200, 255, 210)
        card(im, box, fill, radius=34)
        d = ImageDraw.Draw(im)
        cx = (box[0] + box[2]) / 2; cy = (box[1] + box[3]) / 2 + 12
        x0, y0 = origin(toy, cx, cy, u)
        dim = stt and stt[0] == 'wrong' and lt >= stt[1]
        paint(d, p['opts'][k], x0, y0, u, lambda i, c: (110, 110, 118) if dim else INK)
        if dim:
            # glow the pixels that differ from the real shadow
            S = 12 * 24; ma = mask(p['opts'][k], toy); mb = mask(toy, toy)
            x = Image.fromarray(((ma ^ mb) * 255).astype(np.uint8)).resize((int(S * u / 24), int(S * u / 24)))
            red = Image.new('RGB', x.size, (255, 50, 60))
            im.paste(red, (int(cx - x.size[0] / 2), int(cy - x.size[1] / 2)), x.point(lambda v: 210 if v > 100 else 0))
            d = ImageDraw.Draw(im)
            e = ease_back(clamp01((lt - stt[1]) / 0.25)); s = 70 * e
            for sx in (-1, 1):
                d.line((box[2] - 70 - s, box[1] + 70 - s * sx, box[2] - 70 + s, box[1] + 70 + s * sx), fill=(230, 30, 45), width=18)
        if stt and stt[0] == 'right' and lt >= stt[1]:
            pop = 1 + 0.06 * math.exp(-(lt - stt[1]) * 6)
            d.rounded_rectangle((box[0] - 6 * pop, box[1] - 6 * pop, box[2] + 6 * pop, box[3] + 6 * pop), radius=38, outline=(20, 190, 80), width=14)
        # letter badge
        lx, ly = box[0] + 52, box[1] + 50
        bf = (255, 214, 10) if (stt and stt[0] == 'right' and lt >= stt[1]) else (255, 255, 255)
        d.ellipse((lx - 36, ly - 36, lx + 36, ly + 36), fill=bf, outline=INK, width=5)
        d.text((lx, ly + 2), LET[k], font=font('anton', 48), fill=INK, anchor='mm')
    return d

def headline(ctx, im, text, y, a=1.0, size=110, col=None):
    col = col or ctx.pal['acc']
    sp = text_sprite(text, 'anton', size, col, 12, auto_stroke(col)); scaled_paste(im, sp, W / 2, y, a, maxw=980)

def sfx(ctx):
    out = []
    for s in ctx.tl:
        k = s['kind']
        if k == 'hook': out.append((s['start'], 'boom', 0.6))
        if k == 'intro': out.append((s['start'], 'whoosh', 0.6))
        if k == 'timer':
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        if k == 'reveal':
            offs, tc = reveal_offsets(ctx.spec)
            for o in offs: out.append((s['start'] + o, 'pop', 0.8))
            out.append((s['start'] + tc, 'ding', 0.9))
        if k == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def reveal_states(p, spec=None):
    offs, tc = reveal_offsets(spec); st = [None] * 4; j = 0
    for k in range(4):
        if k == p['answer']: st[k] = ('right', tc)
        else: st[k] = ('wrong', offs[j]); j += 1
    return st

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'rays'))
    if s['kind'] == 'hook':
        p = ctx.P[0]
        draw_toy(ctx, im, p['toy'], ctx.toycols[0]); draw_options(ctx, im, p)
        headline(ctx, im, spec.get('hook_big', 'WHICH SHADOW?'), 290, 0.92 + 0.08 * ease_back(clamp01(lt / 0.45)), 130)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'archivo', W / 2, 1765, 960, 170, pal['fg'], start=56, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    if s['kind'] == 'outro':
        b = ctx.bonus
        draw_toy(ctx, im, b['toy'], ctx.toycols[-1]); draw_options(ctx, im, b)
        headline(ctx, im, spec.get('outro_big', 'BONUS: A, B, C or D?'), 290, ease_back(clamp01(lt / 0.4)), 110)
        d = ImageDraw.Draw(im)
        text_block(d, spec['outro'], 'archivo', W / 2, 1765, 960, 170, pal['fg'], start=56, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    ri = s['ri']; rd = spec['rounds'][ri]; nr = len(spec['rounds']); p = ctx.P[ri]
    d = ImageDraw.Draw(im)
    progress(d, ctx, ri, nr, y=150, w=520)
    d.text((W / 2 + 40, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    draw_toy(ctx, im, p['toy'], ctx.toycols[ri])
    if s['kind'] == 'intro':
        draw_options(ctx, im, p)
        headline(ctx, im, 'FIND ITS SHADOW', 320, ease_back(clamp01(lt / 0.35)), 96)
        caption(ctx, im, t, cy=1765, size=66, fill=pal['fg'], hi=pal['acc'])
    elif s['kind'] == 'timer':
        draw_options(ctx, im, p)
        headline(ctx, im, level_headline(spec, ri, 'WHICH ONE?'), 320, level_pop(spec, lt), 96)
        d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt
        d.ellipse((540 - 92, 1280 - 92, 540 + 92, 1280 + 92), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, 540, 1280, 78, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 16, int(math.ceil(rem)), fill=(255, 255, 255))
        if not strip_on(ctx, t): d.text((W / 2, 1765), 'Decide before the timer ends!', font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else:
        st = reveal_states(p, spec); _, tc = reveal_offsets(spec)
        draw_options(ctx, im, p, st, lt)
        if lt >= tc:
            headline(ctx, im, f"IT'S {LET[p['answer']]}!", 320, 1.0 + 0.18 * math.exp(-(lt - tc) * 7), 120)
        else:
            headline(ctx, im, 'WHICH ONE?', 320, 1.0, 96)
        if not strip_on(ctx, t): caption(ctx, im, t, cy=1765, size=70, fill=pal['fg'], hi=pal['acc'])
    return im
