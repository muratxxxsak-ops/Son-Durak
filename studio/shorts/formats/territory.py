"""'Color Takeover' race (Color Race family, new mechanic, 13 Dec).
A square board of tiles is split between 4 colors. Each color has bouncing balls that can only travel through their
own color: when a ball hits a tile of another color it paints that tile its own color and bounces back.
Territory swings back and forth; when the timer ends, the color owning the most tiles wins.
spec: hook, hook_sub, hook_say, balls[{name,color}] (4 colors), per_color, grid, speed, ball_r, race_time,
      melody, transpose, min_lead_changes, min_margin, win_text, cta, bonus
Everything (every painted tile, every lead change, the winner) comes from the simulation, never written by hand.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

BX0, BY0, BS = 60, 470, 960   # board box
DT = 1 / 240

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def simulate(spec, seed, record=False):
    r = random.Random(seed)
    N = spec.get('grid', 20); ts = BS / N; nc = len(spec['balls']); per = spec.get('per_color', 2)
    sp = spec.get('speed', 520); br = spec.get('ball_r', 13); T = spec.get('race_time', 19)
    tiles = np.zeros((N, N), np.int8)
    half = N // 2
    # quadrants: 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right
    for c in range(nc):
        y0 = 0 if c < 2 else half; x0 = 0 if c % 2 == 0 else half
        tiles[y0:y0 + half, x0:x0 + half] = c
    balls = []
    for c in range(nc):
        y0 = 0 if c < 2 else half; x0 = 0 if c % 2 == 0 else half
        for k in range(per):
            px = (x0 + r.uniform(2, half - 2)) * ts; py = (y0 + r.uniform(2, half - 2)) * ts
            a = r.uniform(0, 2 * math.pi)
            while abs(math.cos(a)) < 0.25 or abs(math.sin(a)) < 0.25: a = r.uniform(0, 2 * math.pi)
            balls.append(dict(c=c, p=[px, py], v=[math.cos(a) * sp, math.sin(a) * sp]))
    def tile_at(x, y):
        i, j = int(y // ts), int(x // ts)
        if 0 <= i < N and 0 <= j < N: return i, j
        return None
    t = 0.0; events = []; frames = []; nextf = 0.0; counts_log = []
    while t < T + 1e-9:
        for b in balls:
            c = b['c']; p = b['p']; v = b['v']
            p[0] += v[0] * DT; p[1] += v[1] * DT
            if p[0] < br: p[0] = br; v[0] = abs(v[0])
            if p[0] > BS - br: p[0] = BS - br; v[0] = -abs(v[0])
            if p[1] < br: p[1] = br; v[1] = abs(v[1])
            if p[1] > BS - br: p[1] = BS - br; v[1] = -abs(v[1])
            hit = False
            ij = tile_at(p[0] + math.copysign(br, v[0]), p[1])
            if ij and tiles[ij] != c:
                tiles[ij] = c; v[0] = -v[0]; hit = True
            ij = tile_at(p[0], p[1] + math.copysign(br, v[1]))
            if ij and tiles[ij] != c:
                tiles[ij] = c; v[1] = -v[1]; hit = True
            ij = tile_at(p[0], p[1])
            if ij and tiles[ij] != c: tiles[ij] = c; hit = True
            if hit:
                events.append((t, 'paint', c))
                j = r.uniform(-0.06, 0.06); ca, sa = math.cos(j), math.sin(j)
                vx, vy = v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca
                # keep the path from going (almost) axis-aligned, which would freeze the battle
                s = math.hypot(vx, vy)
                if abs(vx) < 0.2 * s: vx = math.copysign(0.2 * s, vx or 1)
                if abs(vy) < 0.2 * s: vy = math.copysign(0.2 * s, vy or 1)
                k = sp / math.hypot(vx, vy); v[0], v[1] = vx * k, vy * k
        if t >= nextf - 1e-9:
            cnt = np.bincount(tiles.ravel(), minlength=nc)
            counts_log.append((t, cnt.copy()))
            if record: frames.append(dict(t=t, tiles=tiles.copy(), balls=[(b['p'][0], b['p'][1], b['c']) for b in balls], counts=cnt.copy()))
            nextf += 1 / FPS
        t += DT
    final = np.bincount(tiles.ravel(), minlength=nc)
    leaders = []
    for tt, cnt in counts_log:
        m = cnt.max()
        if (cnt == m).sum() == 1:
            ld = int(cnt.argmax())
            if not leaders or leaders[-1][1] != ld: leaders.append((tt, ld))
    # stable lead changes: the new leader keeps the lead for at least 0.8 s (used for the on-screen flashes)
    stable = []
    for k, (tt, ld) in enumerate(leaders):
        nxt = leaders[k + 1][0] if k + 1 < len(leaders) else T + 1
        if nxt - tt >= 0.8 and (not stable or stable[-1][1] != ld): stable.append((tt, ld))
    srt = sorted(final, reverse=True)
    return dict(stable=stable, events=events, frames=frames, final=final, winner=int(final.argmax()), margin=int(srt[0] - srt[1]),
                leaders=leaders, end=T)

def setup(ctx):
    spec = ctx.spec; best = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 400):
        res = simulate(spec, s)
        # lead changes after the first 2 s, a clear final margin, and the final leader must take the lead late (> 60% of the race)
        lc = [x for x in res['stable'] if x[0] > 2.0]
        if len(lc) >= spec.get('min_lead_changes', 3) and res['margin'] >= spec.get('min_margin', 6) and \
                res['stable'] and res['stable'][-1][1] == res['winner'] and res['stable'][-1][0] > 0.6 * res['end']:
            best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True)
    ctx.end = ctx.sim['end']; ctx.total_override = ctx.end + win_tail(ctx.spec); ctx.seed_used = best
    names = [b['name'] for b in spec['balls']]
    print('territory seed', best, 'final', dict(zip(names, ctx.sim['final'].tolist())), 'winner', names[ctx.sim['winner']],
          'margin', ctx.sim['margin'], 'stable lead changes', [(round(t, 1), names[l]) for t, l in ctx.sim['stable']])

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'mountain')]; out = []; ni = 0; last = -1
    for (t, kind, c) in ctx.sim['events']:
        if t - last < 0.075: continue
        last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.55)); ni += 1
    for k in range(1, 4): out.append((ctx.end - k, 'tick', 0.9))
    for (t, ld) in ctx.sim['stable'][1:]: out.append((t, 'whoosh', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; N = spec.get('grid', 20); ts = BS / N; br = spec.get('ball_r', 13)
    cols = [tuple(b['color']) for b in spec['balls']]; names = [b['name'] for b in spec['balls']]
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=25)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((BX0 - 6, BY0 + 8, BX0 + BS + 18, BY0 + BS + 28), radius=26, fill=(0, 0, 0, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); base = Image.alpha_composite(base.convert('RGBA'), sh).convert('RGB')
        _base[id(ctx)] = base
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    tile_cols = [mix(c, (0, 0, 0), 0.22) for c in cols]
    d.rounded_rectangle((BX0 - 12, BY0 - 12, BX0 + BS + 12, BY0 + BS + 12), radius=24, fill=(20, 20, 26))
    tl = fr['tiles']
    for i in range(N):
        for j in range(N):
            x, y = BX0 + j * ts, BY0 + i * ts
            d.rectangle((x + 1, y + 1, x + ts - 2, y + ts - 2), fill=tile_cols[tl[i, j]])
    for (x, y, c) in fr['balls']:
        x += BX0; y += BY0
        d.ellipse((x - br - 3, y - br - 3, x + br + 3, y + br + 3), fill=(255, 255, 255))
        d.ellipse((x - br + 2, y - br + 2, x + br - 2, y + br - 2), fill=mix(cols[c], (255, 255, 255), 0.25))
    # header (from frame 0)
    text_block(d, spec['hook'], 'anton', W / 2, 245, 820, 220, pal['fg'], start=104, stroke=6)
    if t < ctx.end:
        d.text((W / 2, 400), spec.get('hook_sub', 'PICK YOUR COLOR NOW!'), font=font('archivo', 50), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # share bar + per-color percentages
    cnt = fr['counts']; tot = max(1, int(cnt.sum())); x = BX0; y0, y1 = 1475, 1535
    order = list(range(len(cols)))
    for c in order:
        w = BS * cnt[c] / tot
        d.rectangle((x, y0, x + w, y1), fill=cols[c]); x += w
    d.rounded_rectangle((BX0, y0, BX0 + BS, y1), radius=10, outline=(255, 255, 255), width=4)
    lead = int(cnt.argmax()) if (cnt == cnt.max()).sum() == 1 else None
    cw = BS / len(cols)
    for c in order:
        cx = BX0 + cw * (c + 0.5)
        pct = round(100 * cnt[c] / tot)
        f = font('anton', 74 if c == lead else 60)
        d.text((cx, 1608), f'{pct}%', font=f, fill=cols[c], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        d.text((cx, 1672), names[c].upper(), font=font('archivo', 34), fill=pal['fg'], anchor='mm')
    if t < ctx.end:
        rem = max(0, ctx.end - t)
        lab = f'LEADER: {names[lead].upper()}' if lead is not None else 'TIED!'
        d.text((W / 2 - 90, 1735), lab, font=font('archivo', 46), fill=cols[lead] if lead is not None else pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        tcol = (255, 60, 60) if rem < 3.5 else (255, 255, 255)
        pulse = 1 + (0.12 * math.sin(t * 14) if rem < 3.5 else 0)
        sp = text_sprite(f'0:{int(math.ceil(rem)):02d}', 'anton', 58, tcol, 5, (0, 0, 0))
        scaled_paste(im, sp, W - 150, 1735, pulse, maxw=None)
    # lead change flash
    for (t0, ld) in ctx.sim['stable'][1:]:
        if 0 <= t - t0 < 0.9 and t < ctx.end:
            a = ease_back((t - t0) / 0.3) * (1 if t - t0 < 0.7 else clamp01((0.9 - (t - t0)) / 0.2))
            sp = text_sprite(f'{names[ld].upper()} TAKES THE LEAD!', 'anton', 74, cols[ld], 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, BY0 + BS / 2, a)
    if t >= ctx.end:
        wnr = ctx.sim['winner']; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, BY0 + 170, W - 70, BY0 + 760), radius=40, fill=(0, 0, 0, int(175 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} TAKES THE BOARD!').format(name=names[wnr].upper()), 'anton', 120, cols[wnr], 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, BY0 + 300, a)
        dd = ImageDraw.Draw(im)
        if t > ctx.end + win_at(spec, 0.6):
            pct = round(100 * ctx.sim['final'][wnr] / tot)
            dd.text((W / 2, BY0 + 420), f'{pct}% OF THE BOARD', font=font('archivo', 54), fill=(255, 255, 255), anchor='mm')
        if t > ctx.end + win_at(spec, 0.9):
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, BY0 + 530, 880, 110, pal['fg'], start=54, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, BY0 + 660, 880, 130, pal['acc2'], start=46, stroke=5)
    return im
