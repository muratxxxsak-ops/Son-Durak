"""'Rising Lava Tower' (Color Race family, new mechanic, 17 Dec).
Balls bounce around a tall stone tower full of broken ledges while lava rises from the bottom and speeds up.
Ledges that the lava covers melt away. A ball that touches the lava melts and is out. Last ball above the lava wins.
spec: hook, hook_sub, hook_say, balls[{name,color}], ball_r, gravity, vmin, vmax, rows, gaps_per_row, gap_w,
      lava_v0, lava_acc, end_window [a,b], first_out_min, out_gap_min, melody, transpose, win_text, cta, bonus
Everything (every bounce, every melt, the elimination order and the winner) comes from the simulation, never written by hand.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

X0, X1 = 80, W - 80
YT, YB = 560, 1700
CY = 1130
DT = 1 / 240
TH = 18  # ledge thickness
ORD = {1: '1st', 2: '2nd', 3: '3rd'}
def ordinal(n): return ORD.get(n, f'{n}th')

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def lava_y(spec, t):
    return YB - spec.get('lava_start', 40) - (spec.get('lava_v0', 24) * t + 0.5 * spec.get('lava_acc', 3.0) * t * t)

def ledges(spec, seed):
    """Rows of stone ledges with gaps. Same seed -> same tower."""
    r = random.Random(seed * 7 + 3); rows = spec.get('rows', 6); gw = spec.get('gap_w', 150)
    out = []
    ys = [YB - 110 - k * (YB - 110 - (YT + 150)) / (rows - 1) for k in range(rows)]
    for k, y in enumerate(ys):
        ng = spec.get('gaps_per_row', 2)
        while True:
            cs = sorted(r.uniform(X0 + gw * 0.5, X1 - gw * 0.5) for _ in range(ng))
            if all(b - a > gw * 1.8 for a, b in zip(cs, cs[1:])): break
        xs = [X0] + [v for c in cs for v in (c - gw / 2, c + gw / 2)] + [X1]
        for a, b in zip(xs[0::2], xs[1::2]):
            if b - a > 30: out.append((a, y, b, y + TH))
    return out

def simulate(spec, seed, record=False, tmax=30.0):
    r = random.Random(seed); br = spec.get('ball_r', 24); n = len(spec['balls'])
    g = spec.get('gravity', 1500); vmin = spec.get('vmin', 950); vmax = spec.get('vmax', 1350)
    L = ledges(spec, seed)
    balls = []
    for i in range(n):
        x = X0 + (X1 - X0) * (i + 0.5) / n + r.uniform(-30, 30); ang = r.uniform(-math.pi, 0); sp = r.uniform(400, 800)
        balls.append(dict(p=[x, YT + 70 + r.uniform(0, 40)], v=[sp * math.cos(ang), sp * math.sin(ang)], out=None, place=None))
    t = 0.0; events = []; frames = []; nextf = 0.0; end = None; winner = None; order = []
    while t < tmax:
        ly = lava_y(spec, t)
        live = [i for i, b in enumerate(balls) if b['out'] is None]
        if end is None and len(live) == 1:
            end = t; winner = live[0]; events.append((t, 'win', winner, None))
        if end is not None and t > end + 3.7: break
        if end is None and not live: break
        if end is None and ly < YT + 40: break  # lava reached the top with several alive: invalid seed
        solid = [s for s in L if s[1] < ly - 4]
        for i in live:
            b = balls[i]
            b['v'][1] += g * DT; b['p'][0] += b['v'][0] * DT; b['p'][1] += b['v'][1] * DT
            bounced = False
            # tower walls + ceiling
            if b['p'][0] < X0 + br: b['p'][0] = X0 + br; b['v'][0] = abs(b['v'][0]); bounced = True
            if b['p'][0] > X1 - br: b['p'][0] = X1 - br; b['v'][0] = -abs(b['v'][0]); bounced = True
            if b['p'][1] < YT + br: b['p'][1] = YT + br; b['v'][1] = abs(b['v'][1]); bounced = True
            for (a0, y0, a1, y1) in solid:
                cx = min(max(b['p'][0], a0), a1); cy = min(max(b['p'][1], y0), y1)
                dx = b['p'][0] - cx; dy = b['p'][1] - cy; d = math.hypot(dx, dy)
                if d < br:
                    if d < 1e-6: nx, ny = 0.0, -1.0
                    else: nx, ny = dx / d, dy / d
                    b['p'][0] = cx + nx * br; b['p'][1] = cy + ny * br
                    vn = b['v'][0] * nx + b['v'][1] * ny
                    if vn < 0:
                        b['v'][0] -= 2 * vn * nx; b['v'][1] -= 2 * vn * ny; bounced = True
            if bounced:
                jit = r.uniform(-0.12, 0.12); ca, sa = math.cos(jit), math.sin(jit)
                vx, vy = b['v'][0] * ca - b['v'][1] * sa, b['v'][0] * sa + b['v'][1] * ca
                s = math.hypot(vx, vy) or 1.0; k = min(vmax, max(vmin, s)) / s
                b['v'][0], b['v'][1] = vx * k, vy * k
                events.append((t, 'bounce', i, None))
        for ai in range(len(live)):
            for ci in range(ai + 1, len(live)):
                A, C = balls[live[ai]], balls[live[ci]]
                dx = C['p'][0] - A['p'][0]; dy = C['p'][1] - A['p'][1]; d = math.hypot(dx, dy)
                if 0 < d < 2 * br:
                    nx, ny = dx / d, dy / d; ov = 2 * br - d
                    A['p'][0] -= nx * ov / 2; A['p'][1] -= ny * ov / 2; C['p'][0] += nx * ov / 2; C['p'][1] += ny * ov / 2
                    rv = (C['v'][0] - A['v'][0]) * nx + (C['v'][1] - A['v'][1]) * ny
                    if rv < 0:
                        A['v'][0] += rv * nx; A['v'][1] += rv * ny; C['v'][0] -= rv * nx; C['v'][1] -= rv * ny
                        events.append((t, 'hit', live[ai], live[ci]))
        if end is None:
            for i in live:
                b = balls[i]
                if b['p'][1] + br * 0.4 > ly:
                    b['out'] = t; order.append(i); b['place'] = n - len(order) + 1; b['v'] = [0.0, 0.0]
                    events.append((t, 'out', i, None))
        for b in balls:
            if b['out'] is not None: b['p'][1] = max(b['p'][1], lava_y(spec, t) + 6)
        if record and t >= nextf - 1e-9:
            frames.append(dict(t=t, ly=ly, balls=[(b['p'][0], b['p'][1], b['out']) for b in balls]))
            nextf += 1 / FPS
        t += DT
    melts = sorted([(tt, s) for s in L for tt in [_melt_time(spec, s)] if tt is not None])
    return dict(events=events, end=end, winner=winner, frames=frames, order=order, ledges=L, melts=melts,
                places={i: b['place'] for i, b in enumerate(balls)})

def _melt_time(spec, s):
    # first time lava_y < ledge top + 4
    t = 0.0
    while t < 40:
        if lava_y(spec, t) < s[1] + 4: return t
        t += 0.02
    return None

def setup(ctx):
    spec = ctx.spec; lo, hi = spec.get('end_window', [16, 22]); fmin = spec.get('first_out_min', 3.5); gmin = spec.get('out_gap_min', 1.0)
    best = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 1500):
        res = simulate(spec, s, tmax=hi + 0.5)
        outs = [e[0] for e in res['events'] if e[1] == 'out']
        if res['end'] and lo <= res['end'] <= hi and len(outs) == len(spec['balls']) - 1 and outs[0] >= fmin \
                and all(b - a >= gmin for a, b in zip(outs, outs[1:])) and res['end'] - outs[-2] >= 1.5:
            best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True, tmax=hi + 4.5)
    ctx.end = ctx.sim['end'] or hi; ctx.total_override = ctx.end + win_tail(ctx.spec); ctx.seed_used = best
    names = [spec['balls'][i]['name'] for i in ctx.sim['order']]
    outs = [round(e[0], 1) for e in ctx.sim['events'] if e[1] == 'out']
    print('lavarise seed', best, 'end', round(ctx.end, 2), 'melt order', names, outs,
          'winner', spec['balls'][ctx.sim['winner']]['name'] if ctx.sim['winner'] is not None else None)

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'mountain')]; out = []; ni = 0; last = -1; lh = -1
    for (t, kind, i, j) in ctx.sim['events']:
        if t > ctx.end: break
        if kind == 'bounce':
            if t - last < 0.08: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.55)); ni += 1
        elif kind == 'hit' and t - lh > 0.25:
            lh = t; out.append((t, 'pop', 0.25))
        elif kind == 'out':
            out.append((t, 'boom', 0.45)); out.append((t, 'whoosh', 0.4))
    for (tm, s) in ctx.sim['melts']:
        if tm < ctx.end: out.append((tm, 'tock', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

_base = {}
def lava_poly(ly, t, x0=X0, x1=X1, amp=9):
    pts = [(x0, YB + 60)]
    for k in range(0, 41):
        x = x0 + (x1 - x0) * k / 40
        pts.append((x, ly + amp * math.sin(x / 55 + t * 3.1) + amp * 0.5 * math.sin(x / 23 - t * 4.7)))
    pts.append((x1, YB + 60)); return pts

def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; br = spec.get('ball_r', 24)
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=-20).convert('RGB'); d0 = ImageDraw.Draw(base)
        stone = tuple(spec.get('tower', [34, 26, 30]))
        d0.rectangle((X0 - 22, YT - 22, X1 + 22, YB + 22), fill=(10, 8, 10))
        d0.rectangle((X0, YT, X1, YB), fill=stone)
        rr = random.Random(11)
        for row in range(int((YB - YT) / 60) + 1):  # brick pattern on the back wall
            y = YT + row * 60; off = 0 if row % 2 else 55
            d0.line((X0, y, X1, y), fill=mix(stone, (0, 0, 0), 0.35), width=2)
            for x in range(int(X0 + off), int(X1), 110):
                d0.line((x, y, x, min(YB, y + 60)), fill=mix(stone, (0, 0, 0), 0.35), width=2)
        _base[id(ctx)] = base
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    ly = fr['ly'] if t < ctx.end + 0.01 else ctx.sim['frames'][min(int(ctx.end * FPS), len(ctx.sim['frames']) - 1)]['ly']
    # ledges (glow red as lava approaches, vanish once covered)
    for s in ctx.sim['ledges']:
        a0, y0, a1, y1 = s
        if y0 >= ly - 4: continue
        heat = clamp01(1 - (ly - y0) / 160)
        top = mix((150, 140, 150), (255, 120, 40), heat); side = mix((80, 74, 84), (180, 50, 20), heat)
        d.rectangle((a0, y0, a1, y1), fill=side); d.rectangle((a0, y0, a1, y0 + 6), fill=top)
    # glow layer for lava + balls
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    # balls (melting ones sink and darken)
    for i, (x, y, out) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color'])
        if out is not None:
            k = clamp01((t - out) / 0.9)
            if k >= 1: continue
            s = br * (1 - 0.7 * k); c2 = mix(col, (40, 10, 0), k)
            d.ellipse((x - s, y - s + 18 * k, x + s, y + s + 18 * k), fill=c2); continue
        for back in range(1, 6):
            j = fi - back
            if j < 0: break
            q = ctx.sim['frames'][j]['balls'][i]; s = br * (1 - back / 7)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(tuple(spec.get('tower', [34, 26, 30])), col, 0.5 * (1 - back / 6)))
        d.ellipse((x - br, y - br, x + br, y + br), fill=col, outline=(255, 255, 255), width=4)
        d.ellipse((x - br * 0.45, y - br * 0.55, x - br * 0.05, y - br * 0.2), fill=mix(col, (255, 255, 255), 0.6))
        gd.ellipse(((x - br * 1.6) / 4, (y - br * 1.6) / 4, (x + br * 1.6) / 4, (y + br * 1.6) / 4), fill=col)
    # lava
    lv = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lv)
    ld.polygon(lava_poly(ly, t), fill=(255, 70, 0, 255))
    ld.polygon(lava_poly(ly + 26, t * 1.3, amp=6), fill=(220, 30, 0, 255))
    rb = random.Random(int(t * 4))
    for k in range(7):  # bubbles
        bx = X0 + 40 + ((k * 137 + int(t * 60)) % (X1 - X0 - 80)); ph = (t * 1.7 + k * 0.37) % 1.0
        bs = 6 + 8 * ph; by = ly + 30 - 26 * ph
        ld.ellipse((bx - bs, by - bs, bx + bs, by + bs), outline=(255, 220, 80, int(255 * (1 - ph))), width=3)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((X0, YT, X1, YB), fill=(255, 255, 255, 255))
    lv = ImageChops.multiply(lv, ov)
    im = Image.alpha_composite(im.convert('RGBA'), lv).convert('RGB')
    gd.polygon([(p[0] / 4, p[1] / 4) for p in lava_poly(ly, t)], fill=(255, 90, 0))
    gl = gl.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.5))); d = ImageDraw.Draw(im)
    # tower frame drawn over the lava edge
    d.rectangle((X0 - 22, YT - 22, X1 + 22, YB + 22), outline=(10, 8, 10), width=22)
    # lava height meter on the right frame
    hp = clamp01((YB - ly) / (YB - YT))
    d.rectangle((X1 + 6, YT, X1 + 16, YB), fill=(40, 30, 30)); d.rectangle((X1 + 6, YB - (YB - YT) * hp, X1 + 16, YB), fill=(255, 110, 0))
    # melt popups
    for (t0, kind, i, j) in ctx.sim['events']:
        if kind == 'out' and 0 <= t - t0 < 1.1 and t0 < ctx.end + 0.01:
            b = spec['balls'][i]; a = ease_back((t - t0) / 0.35)
            sp = text_sprite(f"{b['name'].upper()} MELTED!", 'anton', 92, tuple(b['color']), 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, YT + 90, a)
    d = ImageDraw.Draw(im)
    text_block(d, spec['hook'], 'anton', W / 2, 290, 820, 210, pal['fg'], start=110, stroke=6)
    if t < ctx.end:
        text_block(d, spec.get('hook_sub', 'PICK YOUR COLOR NOW!'), 'archivo', W / 2, 445, 900, 70, pal['acc2'], start=50, stroke=5)
    # status row under the tower
    nb = len(spec['balls']); nout = sum(1 for b in fr['balls'] if b[2] is not None and b[2] <= t)
    cw = (W - 120) / nb
    for i, (x, y, out) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color']); cx = 60 + cw * i + cw / 2; cy = 1782
        dead = out is not None
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=mix(col, (40, 40, 40), 0.7) if dead else col, outline=(255, 255, 255), width=3)
        if dead:
            d.line((cx - 20, cy - 20, cx + 20, cy + 20), fill=(255, 255, 255), width=6)
            d.line((cx - 20, cy + 20, cx + 20, cy - 20), fill=(255, 255, 255), width=6)
        lab = ordinal(ctx.sim['places'][i]) if dead else spec['balls'][i]['name'].upper()
        d.text((cx, cy + 50), lab, font=font('archivo', 28), fill=pal['mut'] if dead else pal['fg'], anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    if t < ctx.end:
        d.text((W / 2, 1880), spec.get('alive_label', 'ABOVE THE LAVA: {n}').format(n=nb - nout),
               font=font('archivo', 40), fill=pal['fg'], anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    if t >= ctx.end and ctx.sim['winner'] is not None:
        b = spec['balls'][ctx.sim['winner']]; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, CY - 300, W - 70, CY + 320), radius=40, fill=(0, 0, 0, int(185 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} SURVIVES!').format(name=b['name'].upper()), 'anton', 120, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY - 170, a)
        dd = ImageDraw.Draw(im)
        if t > ctx.end + win_at(spec, 0.6):
            dd.text((W / 2, CY - 50), 'LAST BALL ABOVE THE LAVA', font=font('archivo', 50), fill=(255, 255, 255), anchor='mm')
        if t > ctx.end + win_at(spec, 0.9):
            text_block(dd, spec.get('cta', 'Did your color survive?'), 'archivo', W / 2, CY + 70, 880, 110, pal['fg'], start=54, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, CY + 210, 880, 130, pal['acc2'], start=46, stroke=5)
    return im
