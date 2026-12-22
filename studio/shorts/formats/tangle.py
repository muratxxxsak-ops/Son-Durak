"""Tangled lines (21 Dec 2026, new eye/attention format): "Which Line Leads to the Cookie?"
Lettered starts (A..E) on top, tangled lines run down to plates at the bottom; only one plate holds the cookie.
The viewer follows the lines with their EYES only and picks a letter before the timer ends.
Nothing is hand-picked: every line passes a stack of levels; at each level the lines take a seeded permutation
of x-slots (distinct slots -> lines never touch at a level; between levels they move on smoothstep S-curves, so two
lines cross exactly once per order swap -> clean X crossings, counted in code). The answer = the line whose end
plate has the cookie, computed by following the permutation chain. Rules from the seed: minimum crossings per round,
answer != previous round's answer, and (from round 2) the answer is NOT the line that starts right above the cookie
(the "straight down" trap) and the line right above the cookie must itself wander away.
Reveal: the answer line is traced from its letter with a glowing dot (pop at each level), then the cookie
plate pops (ding + crunch). Outro = BONUS tangle without the answer ("Comment your letter") + "?/3".
spec: hook_big, hook, hook_say, rounds[{label, task, say, lines, levels, min_cross, time?}],
      bonus{lines, levels, min_cross}, outro_big, outro, outro_say, seed, ink?"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_in_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, level_headline, level_pop, strip_on

LET = 'ABCDE'
CARD = (50, 380, 1030, 1690)
Y_START, Y0, Y1, Y_END = 452, 535, 1515, 1600
X_L, X_R = 150, 930
INK = (28, 28, 38)
SS = 2                                     # supersampling for the static line art

# ------------------------------------------------------------------ puzzle generation
def slot_xs(n, r, jitter):
    xs = [X_L + (X_R - X_L) * k / (n - 1) for k in range(n)]
    return [x + (r.uniform(-jitter, jitter) if 0 < k < n - 1 else 0) for k, x in enumerate(xs)]

def inversions(a, b):
    """a, b: slot index of each line on two consecutive levels -> number of crossings between them."""
    n = len(a); c = 0
    for i in range(n):
        for j in range(i + 1, n):
            if (a[i] - a[j]) * (b[i] - b[j]) < 0: c += 1
    return c

def plan(seed, ri, rd, prev):
    r = random.Random(seed * 977 + ri * 31 + 11)
    n = int(rd['lines']); L = int(rd['levels']); need = int(rd.get('min_cross', 3))
    for _ in range(6000):
        # slot index of every line on every level; level 0 = identity (A..E left to right)
        lv = [list(range(n))]
        for k in range(1, L):
            p = list(range(n)); r.shuffle(p)
            if p == lv[-1]: continue
            lv.append(p)
        if len(lv) != L: continue
        cross = sum(inversions(lv[k], lv[k + 1]) for k in range(L - 1))
        if cross < need or cross > need + 6: continue
        # no line may stay in the same slot on every level (boring straight line)
        if any(all(lv[k][i] == lv[0][i] for k in range(L)) for i in range(n)): continue
        prize = r.randrange(n)                       # bottom slot holding the cookie
        ans = lv[-1].index(prize)                    # line (= start letter) that ends there
        if ans == prev: continue
        if ri >= 1 and ans == prize: continue        # 'straight down' would be right: too easy
        if ri >= 1 and lv[-1][prize] == prize: continue
        xs = [slot_xs(n, r, 34 if 0 < k < L - 1 else 0) for k in range(L)]
        return dict(n=n, L=L, lv=lv, xs=xs, prize=prize, answer=ans, crossings=cross)
    raise RuntimeError('no tangle')

def plans(spec):
    out = []; prev = None; seed = spec.get('seed', 1)
    for ri, rd in enumerate(spec['rounds']):
        p = plan(seed, ri, rd, prev); out.append(p); prev = p['answer']
    bonus = plan(seed, 9, spec['bonus'], prev) if spec.get('bonus') else None
    return out, bonus

def level_y(p, k):
    return Y0 + (Y1 - Y0) * k / (p['L'] - 1)

def path(p, i, steps=26):
    """polyline of line i (lead-in from the letter, S-curves between levels, lead-out to the plate)."""
    pts = [(p['xs'][0][p['lv'][0][i]], Y_START + 40)]
    for k in range(p['L'] - 1):
        xa = p['xs'][k][p['lv'][k][i]]; xb = p['xs'][k + 1][p['lv'][k + 1][i]]
        ya, yb = level_y(p, k), level_y(p, k + 1)
        for s in range(steps + (1 if k == p['L'] - 2 else 0)):
            u = s / steps; e = u * u * (3 - 2 * u)
            pts.append((xa + (xb - xa) * e, ya + (yb - ya) * u))
    pts.append((p['xs'][-1][p['lv'][-1][i]], Y_END - 50))
    return pts

def arc_len(pts):
    acc = [0.0]
    for a, b in zip(pts, pts[1:]): acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return acc

# ------------------------------------------------------------------ drawing
def cookie(d, cx, cy, r, s=1.0):
    r *= s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(214, 156, 84), outline=(120, 72, 30), width=max(2, int(r * 0.08)))
    for ax, ay, rr in [(-0.4, -0.3, 0.14), (0.25, -0.45, 0.11), (0.35, 0.2, 0.15), (-0.2, 0.35, 0.12), (0.02, -0.02, 0.1)]:
        d.ellipse((cx + ax * r - rr * r, cy + ay * r - rr * r, cx + ax * r + rr * r, cy + ay * r + rr * r), fill=(70, 38, 20))

def plate(d, cx, cy, r, full=False):
    d.ellipse((cx - r - 10, cy - r * 0.62 - 6, cx + r + 10, cy + r * 0.62 + 6), fill=(255, 255, 255), outline=(150, 150, 165), width=4)
    d.ellipse((cx - r * 0.68, cy - r * 0.40, cx + r * 0.68, cy + r * 0.40), outline=(205, 205, 215), width=3)

_cache = {}
def art(ctx, p, key, dim_except=None):
    """static, anti-aliased line art for one puzzle (cached)."""
    k = (id(ctx), key, dim_except)
    if k in _cache: return _cache[k]
    bw, bh = CARD[2] - CARD[0], CARD[3] - CARD[1]
    im = Image.new('RGBA', (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = tuple(ctx.spec.get('ink', INK))
    order = list(range(p['n']))
    for i in order:
        if dim_except is not None and i == dim_except: continue
        col = ink if dim_except is None else mix(ink, (250, 250, 250), 0.72)
        pts = [((x - CARD[0]) * SS, (y - CARD[1]) * SS) for x, y in path(p, i)]
        d.line(pts, fill=col, width=13 * SS, joint='curve')
        for q in (pts[0], pts[-1]):
            d.ellipse((q[0] - 6.5 * SS, q[1] - 6.5 * SS, q[0] + 6.5 * SS, q[1] + 6.5 * SS), fill=col)
    im = im.resize((bw, bh), Image.LANCZOS)
    _cache[k] = im; return im

def ends(ctx, im, p, pop=None, show_cookie=True):
    d = ImageDraw.Draw(im)
    for s in range(p['n']):
        x = p['xs'][-1][s]
        plate(d, x, Y_END, 58)
        if s == p['prize'] and show_cookie:
            sc = 1.0 if pop is None else 1.0 + 0.35 * math.exp(-pop * 6) * abs(math.cos(pop * 9))
            cookie(d, x, Y_END - 8, 40, sc)
    return d

def starts(ctx, im, p, hi=None, ok=None):
    d = ImageDraw.Draw(im)
    for i in range(p['n']):
        x = p['xs'][0][p['lv'][0][i]]
        f = (255, 255, 255)
        if hi == i: f = (255, 214, 10)
        if ok == i: f = (60, 220, 110)
        d.ellipse((x - 44, Y_START - 44, x + 44, Y_START + 44), fill=f, outline=INK, width=6)
        d.text((x, Y_START + 3), LET[i], font=font('anton', 56), fill=INK, anchor='mm')
    return d

def board(ctx, im, p, key, trace=None, lt=0.0):
    """trace = (line index, progress 0..1) or None"""
    card(im, CARD, (250, 249, 244), radius=46)
    if trace is None:
        a = art(ctx, p, key); im.paste(a, (CARD[0], CARD[1]), a)
        ends(ctx, im, p); starts(ctx, im, p)
        return
    i, pr = trace
    a = art(ctx, p, key, dim_except=i); im.paste(a, (CARD[0], CARD[1]), a)
    pts = path(p, i); acc = arc_len(pts); goal = acc[-1] * clamp01(pr)
    d = ImageDraw.Draw(im); col = ctx.pal['acc2'] if sum(ctx.pal['acc2']) < 600 else (255, 60, 120)
    hot = (255, 70, 40)
    full = [pts[0]]
    for q, s in zip(pts[1:], acc[1:]):
        if s <= goal: full.append(q)
        else:
            j = acc.index(s); a0 = acc[j - 1]; f = (goal - a0) / max(1e-6, s - a0); q0 = pts[j - 1]
            full.append((q0[0] + (q[0] - q0[0]) * f, q0[1] + (q[1] - q0[1]) * f)); break
    if len(full) > 1:
        d.line(full, fill=(255, 255, 255), width=26, joint='curve')
        d.line(full, fill=hot, width=16, joint='curve')
    hx, hy = full[-1]
    d.ellipse((hx - 22, hy - 22, hx + 22, hy + 22), fill=(255, 230, 90), outline=hot, width=6)
    done = pr >= 1.0
    ends(ctx, im, p, pop=(lt if done else None))
    starts(ctx, im, p, hi=i if not done else None, ok=i if done else None)
    if done:
        x = p['xs'][-1][p['prize']]
        d = ImageDraw.Draw(im); d.ellipse((x - 74, Y_END - 54, x + 74, Y_END + 50), outline=(20, 190, 80), width=10)

def headline(ctx, im, text, y, a=1.0, size=110, col=None, cx=W / 2, maxw=980):
    col = col or ctx.pal['acc']
    sp = text_sprite(text, 'anton', size, col, 12, auto_stroke(col)); scaled_paste(im, sp, cx, y, min(a, maxw / sp.size[0]), maxw=maxw)

# ------------------------------------------------------------------ timeline
TRACE = 1.7     # seconds of the tracing animation in the reveal

def trace_t(spec): return 1.15 if spec.get('levels_mode') else TRACE

def build_levels(spec):
    """21 Dec rules (GROWTH §B): puzzle + timer from frame 0 with the voice on top, no intro/outro screens."""
    P, _ = plans(spec); segs = []; n = len(spec['rounds']); tr = trace_t(spec)
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 3.0)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=f"It's {LET[P[i]['answer']]}!", delay=tr + 0.02, min=tr + (1.4 if i == n - 1 else 0.95), pad=0.1))
    return segs

def build(spec):
    if spec.get('levels_mode'): return build_levels(spec)
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.25)]
    P, _ = plans(spec)
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='intro', ri=i, say=rd['say'], min=1.1, pad=0.1))
        segs.append(dict(kind='timer', ri=i, min=float(rd.get('time', 3.0)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=f"It's {LET[P[i]['answer']]}!", delay=TRACE + 0.05, min=TRACE + 1.2, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=3.4, pad=0.6))
    return segs

def setup(ctx):
    ctx.P, ctx.bonus = plans(ctx.spec)

def sfx(ctx):
    out = []
    for s in ctx.tl:
        k = s['kind']
        if k == 'hook': out.append((s['start'], 'boom', 0.6))
        if k == 'intro': out.append((s['start'], 'whoosh', 0.6))
        if k == 'timer':
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        if k == 'reveal':
            p = ctx.P[s['ri']]
            for j in range(1, p['L']): out.append((s['start'] + trace_t(ctx.spec) * j / p['L'], 'pop', 0.55))
            out.append((s['start'] + trace_t(ctx.spec), 'ding', 0.9))
        if k == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'grid'))
    if s['kind'] == 'hook':
        p = ctx.P[0]; board(ctx, im, p, 'r0')
        headline(ctx, im, spec.get('hook_big', 'WHO GETS THE COOKIE?'), 290, 0.92 + 0.08 * ease_back(clamp01(lt / 0.45)), 118)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'archivo', W / 2, 1790, 960, 150, pal['fg'], start=54, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    if s['kind'] == 'outro':
        b = ctx.bonus; board(ctx, im, b, 'bonus')
        headline(ctx, im, spec.get('outro_big', 'BONUS: WHICH LETTER?'), 290, ease_back(clamp01(lt / 0.4)), 106)
        d = ImageDraw.Draw(im)
        text_block(d, spec['outro'], 'archivo', W / 2, 1790, 960, 150, pal['fg'], start=54, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    ri = s['ri']; rd = spec['rounds'][ri]; nr = len(spec['rounds']); p = ctx.P[ri]
    d = ImageDraw.Draw(im)
    progress(d, ctx, ri, nr, y=150, w=520)
    d.text((W / 2 + 40, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    if s['kind'] == 'intro':
        board(ctx, im, p, f'r{ri}')
        headline(ctx, im, 'EYES ONLY!', 320, ease_back(clamp01(lt / 0.35)), 96)
        caption(ctx, im, t, cy=1790, size=66, fill=pal['fg'], hi=pal['acc'])
    elif s['kind'] == 'timer':
        board(ctx, im, p, f'r{ri}')
        headline(ctx, im, level_headline(spec, ri, 'WHICH LETTER?'), 320, level_pop(spec, lt), 84 if spec.get('levels_mode') else 96, cx=W / 2 + (45 if spec.get('levels_mode') else 0), maxw=780 if spec.get('levels_mode') else 980)
        d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt
        cx, cy = (112, 318) if spec.get('levels_mode') else (150, 1790)
        d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 58, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 13, int(math.ceil(rem)), fill=(255, 255, 255))
        if not strip_on(ctx, t): d.text((W / 2 + (0 if spec.get('levels_mode') else 70), 1790), 'No fingers. Just your eyes!', font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else:
        tr = trace_t(spec); pr = clamp01(lt / tr); pr = ease_in_out(pr) if pr < 1 else 1.0
        board(ctx, im, p, f'r{ri}', trace=(p['answer'], pr), lt=max(0.0, lt - tr))
        if lt >= tr:
            headline(ctx, im, f"IT'S {LET[p['answer']]}!", 320, 1.0 + 0.18 * math.exp(-(lt - tr) * 7), 120)
        else:
            headline(ctx, im, 'FOLLOW IT...', 320, 1.0, 96)
        if not strip_on(ctx, t): caption(ctx, im, t, cy=1790, size=70, fill=pal['fg'], hi=pal['acc'])
    return im
