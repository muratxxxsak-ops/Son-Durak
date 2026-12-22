"""'Maze Race' (Color Race family, new format, 19 Dec).
A square maze, 4 balls start in the 4 corners and race to the glowing goal in the center.
Each ball explores on its own: at every junction it picks a random corridor it has not tried yet; at a dead end it
backtracks. Its current route is drawn as a thick line in its color, abandoned dead ends stay as faded tiles.
Live "steps to the center" per color (true shortest-path distance from the ball's cell), leader label, lead-change flash.
spec: hook, hook_sub, hook_say, balls[{name,color}] (4), grid (odd), loops (fraction of extra walls removed),
      speed (cells per second), end_window [a,b], min_lead_changes, close_finish, melody, transpose,
      win_text, cta, bonus
Everything (the maze, every turn, every dead end, the lead changes and the winner) comes from the seeded simulation,
never written by hand.
"""
import math, random
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
from engine import auto_stroke, W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

BX0, BY0, BS = 60, 470, 960
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]   # (dx, dy): N E S W

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def make_maze(N, seed, loops):
    r = random.Random(seed * 13 + 5)
    opn = {(x, y): set() for x in range(N) for y in range(N)}
    c = N // 2; stack = [(c, c)]; seen = {(c, c)}
    while stack:
        x, y = stack[-1]
        nb = [(x + dx, y + dy) for dx, dy in DIRS if 0 <= x + dx < N and 0 <= y + dy < N and (x + dx, y + dy) not in seen]
        if not nb: stack.pop(); continue
        n = r.choice(nb); opn[(x, y)].add(n); opn[n].add((x, y)); seen.add(n); stack.append(n)
    walls = [((x, y), (x + 1, y)) for x in range(N - 1) for y in range(N)] + [((x, y), (x, y + 1)) for x in range(N) for y in range(N - 1)]
    walls = [w for w in walls if w[1] not in opn[w[0]]]
    r.shuffle(walls)
    for a, b in walls[:int(len(walls) * loops)]:
        opn[a].add(b); opn[b].add(a)
    return opn

def bfs(opn, goal):
    dist = {goal: 0}; q = deque([goal])
    while q:
        u = q.popleft()
        for v in opn[u]:
            if v not in dist: dist[v] = dist[u] + 1; q.append(v)
    return dist

def simulate(spec, seed, record=False):
    N = spec.get('grid', 15); opn = make_maze(N, seed, spec.get('loops', 0.08))
    goal = (N // 2, N // 2); dist = bfs(opn, goal)
    r = random.Random(seed)
    starts = [(0, 0), (N - 1, 0), (0, N - 1), (N - 1, N - 1)][:len(spec['balls'])]
    step = 1.0 / spec.get('speed', 9.0)
    balls = [dict(stack=[s], seen={s}, dead=[], prev=s) for s in starts]
    hist = []   # one snapshot per step (routes and dead ends only when recording)
    events = []; leaders = []; k = 0; winner = None
    snap = lambda: [dict(prev=b['prev'], cur=b['stack'][-1], stack=list(b['stack']) if record else None,
                         dead=list(b['dead']) if record else None) for b in balls]
    hist.append(snap())
    while winner is None and k < 4000:
        k += 1; t = k * step
        for i, b in enumerate(balls):
            cur = b['stack'][-1]; b['prev'] = cur
            nb = sorted(v for v in opn[cur] if v not in b['seen'])
            if nb:
                n = r.choice(nb); b['seen'].add(n); b['stack'].append(n)
            else:
                if len(b['stack']) > 1:
                    b['dead'].append(b['stack'].pop())
                events.append((t, 'back', i))
            if b['stack'][-1] == goal and winner is None: winner = i
        d = [dist[b['stack'][-1]] for b in balls]
        m = min(d)
        if d.count(m) == 1:
            ld = d.index(m)
            if not leaders or leaders[-1][1] != ld: leaders.append((t, ld))
        hist.append(snap())
    end = k * step
    stable = []
    for j, (tt, ld) in enumerate(leaders):
        nxt = leaders[j + 1][0] if j + 1 < len(leaders) else end + 1
        if (nxt - tt >= 0.8 or j + 1 == len(leaders)) and (not stable or stable[-1][1] != ld): stable.append((tt, ld))
    final_d = [dist[b['stack'][-1]] for b in balls]
    second = sorted(final_d)[1]
    return dict(opn=opn, dist=dist, goal=goal, N=N, hist=hist, step=step, end=end, winner=winner, stable=stable,
                final_d=final_d, second=second, events=events, starts=starts, d0=[dist[s] for s in starts])

def setup(ctx):
    spec = ctx.spec; best = None; a, b = spec.get('end_window', [16, 21])
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 1500):
        res = simulate(spec, s)
        lc = [x for x in res['stable'] if x[0] > 2.0]
        if a <= res['end'] <= b and res['winner'] is not None and len(lc) >= spec.get('min_lead_changes', 3) and \
                res['stable'] and res['stable'][-1][1] == res['winner'] and res['stable'][-1][0] > 0.5 * res['end'] and \
                1 <= res['second'] <= spec.get('close_finish', 6):
            best = s; break
    if best is None: best = spec.get('seed', 1); print('maze: no seed met all rules, using', best)
    ctx.sim = simulate(spec, best, record=True); ctx.seed_used = best
    ctx.end = ctx.sim['end']; ctx.total_override = ctx.end + win_tail(ctx.spec)
    names = [x['name'] for x in spec['balls']]
    print('maze seed', best, 'end', round(ctx.end, 2), 'winner', names[ctx.sim['winner']], 'start dist', ctx.sim['d0'],
          'final dist', ctx.sim['final_d'], 'leads', [(round(t, 1), names[l]) for t, l in ctx.sim['stable']])

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'canon')]; out = []; st = ctx.sim['step']; n = len(ctx.sim['hist'])
    ni = 0; t = 0.0
    while t < ctx.end - 1e-6:
        out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 0)}", 0.42)); ni += 1; t += st * 2
    lastb = -1
    for (tt, kind, i) in ctx.sim['events']:
        if tt - lastb < 0.35: continue
        lastb = tt; out.append((tt, 'pop', 0.22))
    for (tt, ld) in ctx.sim['stable'][1:]: out.append((tt, 'whoosh', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

_base = {}
def cell_xy(c, ts):
    return BX0 + (c[0] + 0.5) * ts, BY0 + (c[1] + 0.5) * ts

def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; sim = ctx.sim; N = sim['N']; ts = BS / N
    cols = [tuple(b['color']) for b in spec['balls']]; names = [b['name'] for b in spec['balls']]
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=30).convert('RGBA')
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((BX0 - 6, BY0 + 10, BX0 + BS + 18, BY0 + BS + 30), radius=26, fill=(0, 0, 0, 120))
        base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((BX0 - 14, BY0 - 14, BX0 + BS + 14, BY0 + BS + 14), radius=22, fill=(24, 22, 34))
        walls = Image.new('RGBA', (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(walls); wc = (235, 228, 210); lw = 7
        for (x, y), nb in sim['opn'].items():
            x0, y0 = BX0 + x * ts, BY0 + y * ts
            if (x, y - 1) not in nb: wd.line((x0, y0, x0 + ts, y0), fill=wc, width=lw)
            if (x - 1, y) not in nb: wd.line((x0, y0, x0, y0 + ts), fill=wc, width=lw)
            if x == N - 1: wd.line((x0 + ts, y0, x0 + ts, y0 + ts), fill=wc, width=lw)
            if y == N - 1: wd.line((x0, y0 + ts, x0 + ts, y0 + ts), fill=wc, width=lw)
        for x in range(N + 1):
            for y in range(N + 1):
                px, py = BX0 + x * ts, BY0 + y * ts; wd.ellipse((px - lw / 2, py - lw / 2, px + lw / 2, py + lw / 2), fill=wc)
        _base[id(ctx)] = (base.convert('RGB'), walls)
    base, walls = _base[id(ctx)]
    im = base.copy(); d = ImageDraw.Draw(im)
    st = sim['step']; run = min(t, ctx.end)
    k = min(int(run / st), len(sim['hist']) - 1); fr = sim['hist'][k]
    nxt = sim['hist'][min(k + 1, len(sim['hist']) - 1)]; f = clamp01((run - k * st) / st) if t < ctx.end else 1.0
    if t >= ctx.end: fr = nxt = sim['hist'][-1]
    gx, gy = cell_xy(sim['goal'], ts)
    # goal glow
    pr = ts * (0.42 + 0.06 * math.sin(t * 6))
    d.rounded_rectangle((gx - pr, gy - pr, gx + pr, gy + pr), radius=12, fill=(255, 214, 10))
    # faded dead ends + route lines
    for i, b in enumerate(nxt):
        dc = mix(cols[i], (24, 22, 34), 0.62)
        for c in b['dead']:
            cx, cy = cell_xy(c, ts); h = ts * 0.34
            d.rectangle((cx - h, cy - h, cx + h, cy + h), fill=dc)
    for i, b in enumerate(nxt):
        pts = [cell_xy(c, ts) for c in b['stack']]
        if len(pts) > 1: d.line(pts, fill=mix(cols[i], (0, 0, 0), 0.15), width=int(ts * 0.34), joint='curve')
        for p in pts[:1]: d.ellipse((p[0] - ts * 0.17, p[1] - ts * 0.17, p[0] + ts * 0.17, p[1] + ts * 0.17), fill=mix(cols[i], (0, 0, 0), 0.15))
    im.paste(walls, (0, 0), walls); d = ImageDraw.Draw(im)
    br = ts * 0.3
    for i in range(len(cols)):
        a = fr[i]['cur'] if t < ctx.end else nxt[i]['cur']; b = nxt[i]['cur']
        ax, ay = cell_xy(a, ts); bx, by = cell_xy(b, ts)
        x = ax + (bx - ax) * f; y = ay + (by - ay) * f
        d.ellipse((x - br - 4, y - br - 4, x + br + 4, y + br + 4), fill=(255, 255, 255))
        d.ellipse((x - br + 1, y - br + 1, x + br - 1, y + br - 1), fill=cols[i])
    # header
    text_block(d, spec['hook'], 'anton', W / 2, 245, 820, 220, pal['fg'], start=104, stroke=6)
    if t < ctx.end:
        d.text((W / 2, 400), spec.get('hook_sub', 'PICK YOUR COLOR NOW!'), font=font('archivo', 50), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['acc2']))
    # live distance panel
    dist = sim['dist']; cur = [dist[x['cur']] for x in nxt]; d0 = sim['d0']
    m = min(cur); lead = cur.index(m) if cur.count(m) == 1 else None
    d.text((W / 2, 1478), 'STEPS TO THE CENTER', font=font('archivo', 36), fill=pal['fg'], anchor='mm', stroke_width=4, stroke_fill=auto_stroke(pal['fg']))
    cw = BS / len(cols)
    for i in range(len(cols)):
        cx = BX0 + cw * (i + 0.5)
        big = (i == lead and t < ctx.end) or (t >= ctx.end and i == sim['winner'])
        d.text((cx, 1560), str(cur[i]), font=font('anton', 84 if big else 64), fill=cols[i], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        bw = cw - 50; fx = clamp01(1 - cur[i] / max(1, max(d0)))
        d.rounded_rectangle((cx - bw / 2, 1615, cx + bw / 2, 1637), radius=11, fill=(0, 0, 0))
        if fx > 0.01: d.rounded_rectangle((cx - bw / 2, 1615, cx - bw / 2 + bw * fx, 1637), radius=11, fill=cols[i])
        d.text((cx, 1672), names[i].upper(), font=font('archivo', 34), fill=pal['fg'], anchor='mm', stroke_width=3, stroke_fill=auto_stroke(pal['fg']))
    if t < ctx.end:
        lab = f'CLOSEST: {names[lead].upper()}' if lead is not None else 'NECK AND NECK!'
        d.text((W / 2, 1740), lab, font=font('archivo', 46), fill=cols[lead] if lead is not None else pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0) if lead is not None else auto_stroke(pal['fg']))
    for (t0, ld) in sim['stable'][1:]:
        if 0 <= t - t0 < 0.9 and t < ctx.end:
            a = ease_back((t - t0) / 0.3) * (1 if t - t0 < 0.7 else clamp01((0.9 - (t - t0)) / 0.2))
            sp = text_sprite(f'{names[ld].upper()} TAKES THE LEAD!', 'anton', 74, cols[ld], 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, BY0 + BS / 2, a)
    if t >= ctx.end:
        wnr = sim['winner']; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, BY0 + 170, W - 70, BY0 + 760), radius=40, fill=(0, 0, 0, int(180 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} ESCAPES!').format(name=names[wnr].upper()), 'anton', 116, cols[wnr], 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, BY0 + 300, a)
        dd = ImageDraw.Draw(im)
        if t > ctx.end + win_at(spec, 0.6):
            dd.text((W / 2, BY0 + 420), f'CENTER IN {ctx.end:.1f} SECONDS', font=font('archivo', 54), fill=(255, 255, 255), anchor='mm')
        if t > ctx.end + win_at(spec, 0.9):
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, BY0 + 530, 880, 110, pal['fg'], start=54, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, BY0 + 660, 880, 130, pal['acc2'], start=46, stroke=5)
    return im
