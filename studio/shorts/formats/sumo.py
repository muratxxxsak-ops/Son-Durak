"""'Sumo Ring' color race (Color Race family, new mechanic, 12 Dec).
Top-down view of a round platform floating over a void. Balls dash at each other like bumper cars
(random dash timing, aimed at a random rival), bounce off each other, and the platform slowly SHRINKS.
A ball whose centre leaves the platform falls off (shrinks into the void) and is OUT. Last ball on the platform wins.
spec: hook, hook_sub, hook_say, balls[{name,color}], R0, R_min, shrink, ball_r, dash[min,max], dash_gap[min,max],
      friction, bounce, melody, transpose, end_window [min,max], first_out_min, win_text, cta, bonus, alive_label
All results (who falls when, the winner) come from the simulation, never written by hand.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

CX, CY = W / 2, 1010
DT = 1 / 240

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def radius(spec, t):
    return max(spec.get('R_min', 170), spec.get('R0', 430) - spec.get('shrink', 11) * t)

def simulate(spec, seed, record=False, tmax=60):
    r = random.Random(seed)
    br = spec.get('ball_r', 34); n = len(spec['balls'])
    d0, d1 = spec.get('dash', [650, 900]); g0, g1 = spec.get('dash_gap', [0.7, 1.5])
    fr = spec.get('friction', 1.3); bounce = spec.get('bounce', 1.08)
    C = np.array([CX, CY]); ph = r.uniform(0, 2 * math.pi)
    balls = []
    for i in range(n):
        a = ph + 2 * math.pi * i / n; rr = spec.get('R0', 430) * 0.58
        balls.append(dict(p=C + np.array([math.cos(a), math.sin(a)]) * rr, v=np.zeros(2), next=r.uniform(0.35, 1.2),
                          out=None, place=None, fall_p=None))
    t = 0.0; events = []; frames = []; nextf = 0.0; end = None; winner = None; order = []
    while t < tmax:
        live = [i for i, b in enumerate(balls) if b['out'] is None]
        if end is None and len(live) == 1:
            end = t; winner = live[0]; events.append((t, 'win', winner))
        if end is not None and t > end + 3.6: break
        R = radius(spec, t)
        for i in live:
            b = balls[i]
            if t >= b['next'] and end is None:
                rivals = [j for j in live if j != i]
                if rivals:
                    j = r.choice(rivals); dv = balls[j]['p'] - b['p']; dd = math.hypot(*dv) or 1
                    jit = r.uniform(-0.35, 0.35); ca, sa = math.cos(jit), math.sin(jit)
                    u = np.array([dv[0] * ca - dv[1] * sa, dv[0] * sa + dv[1] * ca]) / dd
                    b['v'] = b['v'] * 0.3 + u * r.uniform(d0, d1)
                    events.append((t, 'dash', i))
                b['next'] = t + r.uniform(g0, g1)
            b['v'] = b['v'] * math.exp(-fr * DT)
            b['p'] = b['p'] + b['v'] * DT
        for a_i in range(len(live)):
            for c_i in range(a_i + 1, len(live)):
                a, c = balls[live[a_i]], balls[live[c_i]]; dv = c['p'] - a['p']; dd = math.hypot(*dv)
                if 0 < dd < 2 * br:
                    nn = dv / dd; rel = (a['v'] - c['v']) @ nn
                    if rel > 0:
                        imp = rel * bounce
                        a['v'] = a['v'] - imp * nn; c['v'] = c['v'] + imp * nn
                        if rel > 120: events.append((t, 'hit', live[a_i]))
                    ov = 2 * br - dd; a['p'] -= nn * ov / 2; c['p'] += nn * ov / 2
        if end is None:
            for i in live:
                b = balls[i]
                if math.hypot(*(b['p'] - C)) > R:
                    b['out'] = t; order.append(i); b['place'] = n - len(order) + 1; b['fall_p'] = b['p'].copy()
                    events.append((t, 'out', i))
        for b in balls:
            if b['out'] is not None:
                b['p'] = b['p'] + b['v'] * DT * 0.6; b['v'] = b['v'] * math.exp(-2 * DT)
        if record and t >= nextf - 1e-9:
            frames.append(dict(t=t, R=R, balls=[(b['p'].copy(), b['out']) for b in balls]))
            nextf += 1 / FPS
        t += DT
    return dict(events=events, end=end, winner=winner, frames=frames, order=order,
                places={i: b['place'] for i, b in enumerate(balls)})

def setup(ctx):
    spec = ctx.spec; lo, hi = spec.get('end_window', [19, 25]); fmin = spec.get('first_out_min', 3.5)
    best = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 800):
        res = simulate(spec, s, tmax=hi + 1)
        outs = [e[0] for e in res['events'] if e[1] == 'out']
        if res['end'] and lo <= res['end'] <= hi and outs and outs[0] >= fmin and all(b - a >= 1.1 for a, b in zip(outs, outs[1:])):
            best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True, tmax=hi + 4)
    ctx.end = ctx.sim['end'] or hi
    ctx.total_override = ctx.end + win_tail(ctx.spec)
    names = [spec['balls'][i]['name'] for i in ctx.sim['order']]
    print('sumo seed', best, 'end', round(ctx.end, 2), 'out order', names,
          'winner', spec['balls'][ctx.sim['winner']]['name'] if ctx.sim['winner'] is not None else None)
    ctx.seed_used = best

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'ode')]; out = []; ni = 0; last = -1
    for (t, kind, i) in ctx.sim['events']:
        if kind == 'hit':
            if t - last < 0.09: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.8)); ni += 1
        elif kind == 'dash':
            out.append((t, 'tick', 0.25))
        elif kind == 'out':
            out.append((t, 'whoosh', 0.7)); out.append((t + 0.35, 'pop', 1.0))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

ORD = {1: '1st', 2: '2nd', 3: '3rd'}
def ordinal(n): return ORD.get(n, f'{n}th')

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; br = spec.get('ball_r', 34)
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=15)
        # void around the platform: dark vignette disk with faint stars
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        rv = spec.get('R0', 430) + 90
        od.ellipse((CX - rv, CY - rv, CX + rv, CY + rv), fill=(0, 0, 0, 170))
        ov = ov.filter(ImageFilter.GaussianBlur(30)); base = Image.alpha_composite(base.convert('RGBA'), ov).convert('RGB')
        rr = random.Random(5); bd = ImageDraw.Draw(base)
        for _ in range(70):
            a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, rv - 20); s = rr.uniform(1, 3)
            x, y = CX + math.cos(a) * d, CY + math.sin(a) * d
            bd.ellipse((x - s, y - s, x + s, y + s), fill=mix(pal['bg1'], (255, 255, 255), 0.5))
        _base[id(ctx)] = base
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]; R = fr['R']
    plat = tuple(spec.get('platform', mix(pal['bg2'], (255, 255, 255), 0.25)))
    rim = tuple(spec.get('rim', pal['acc']))
    # platform: side (3D lip), top, rings, hazard rim
    d.ellipse((CX - R, CY - R + 26, CX + R, CY + R + 26), fill=mix(plat, (0, 0, 0), 0.55))
    d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=plat)
    for k in (0.33, 0.66):
        d.ellipse((CX - R * k, CY - R * k, CX + R * k, CY + R * k), outline=mix(plat, (255, 255, 255), 0.25), width=4)
    rot = t * 30
    for k in range(24):
        a0 = rot + k * 15
        d.arc((CX - R, CY - R, CX + R, CY + R), a0, a0 + 7.5, fill=rim, width=14)
        d.arc((CX - R, CY - R, CX + R, CY + R), a0 + 7.5, a0 + 15, fill=(20, 20, 24), width=14)
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.ellipse(((CX - R) / 4, (CY - R) / 4, (CX + R) / 4, (CY + R) / 4), outline=rim, width=3)
    # balls: falling ones first (under), then live ones
    order = sorted(range(len(fr['balls'])), key=lambda i: 0 if fr['balls'][i][1] is not None else 1)
    for i in order:
        p, out = fr['balls'][i]; col = tuple(spec['balls'][i]['color'])
        if out is not None:
            k = clamp01((t - out) / 0.9)
            if k >= 1: continue
            s = br * (1 - 0.85 * k); c2 = mix(col, (0, 0, 0), k * 0.8)
            d.ellipse((p[0] - s, p[1] - s, p[0] + s, p[1] + s), fill=c2)
            continue
        for back in range(1, 7):
            j = fi - back
            if j < 0: break
            q = ctx.sim['frames'][j]['balls'][i][0]; s = br * (1 - back / 8)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(plat, col, 0.5 * (1 - back / 7)))
        d.ellipse((p[0] - br + 6, p[1] - br + 12, p[0] + br + 6, p[1] + br + 12), fill=mix(plat, (0, 0, 0), 0.4))
        d.ellipse((p[0] - br, p[1] - br, p[0] + br, p[1] + br), fill=col, outline=(255, 255, 255), width=4)
        d.ellipse((p[0] - br * 0.45, p[1] - br * 0.55, p[0] - br * 0.05, p[1] - br * 0.2), fill=mix(col, (255, 255, 255), 0.6))
        gd.ellipse(((p[0] - br * 1.5) / 4, (p[1] - br * 1.5) / 4, (p[0] + br * 1.5) / 4, (p[1] + br * 1.5) / 4), fill=col)
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.45))); d = ImageDraw.Draw(im)
    for (t0, kind, i) in ctx.sim['events']:
        if kind == 'out' and 0 <= t - t0 < 1.1:
            b = spec['balls'][i]; a = ease_back((t - t0) / 0.35)
            sp = text_sprite(f"{b['name'].upper()} FELL OFF!", 'anton', 92, tuple(b['color']), 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, 530, a)
    # header from frame 0
    text_block(d, spec['hook'], 'anton', W / 2, 250, 800, 230, pal['fg'], start=110, stroke=6)
    if spec.get('hook_sub') and t < ctx.end:
        d.text((W / 2, 400), spec['hook_sub'], font=font('archivo', 50), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    nb = len(spec['balls']); nout = sum(1 for _, o in fr['balls'] if o is not None)
    bx0, bx1 = 140, W - 140
    d.rounded_rectangle((bx0, 455, bx1, 475), radius=10, fill=mix(pal['bg1'], pal['fg'], 0.18))
    d.rounded_rectangle((bx0, 455, bx0 + (bx1 - bx0) * nout / max(1, nb - 1), 475), radius=10, fill=pal['acc2'])
    # shrinking-ring label
    if t < ctx.end:
        d.text((W / 2, CY + spec.get('R0', 430) + 75), spec.get('shrink_label', 'THE RING IS SHRINKING'), font=font('archivo', 34),
               fill=pal['mut'], anchor='mm')
    cw = (W - 80) / nb
    for i, (p, out) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color']); x = 40 + cw * i + cw / 2; y = 1600
        dead = out is not None
        d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=mix(col, (40, 40, 40), 0.7) if dead else col, outline=(255, 255, 255), width=3)
        if dead:
            d.line((x - 24, y - 24, x + 24, y + 24), fill=(255, 255, 255), width=7)
            d.line((x - 24, y + 24, x + 24, y - 24), fill=(255, 255, 255), width=7)
            d.text((x, y + 66), ordinal(ctx.sim['places'][i]), font=font('archivo', 38), fill=pal['mut'], anchor='mm')
    d.text((W / 2, 1735), spec.get('alive_label', 'STILL ON THE RING: {n}').format(n=nb - nout), font=font('archivo', 50), fill=pal['fg'],
           anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    if t >= ctx.end and ctx.sim['winner'] is not None:
        b = spec['balls'][ctx.sim['winner']]; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, CY - 170, W - 70, CY + 340), radius=40, fill=(0, 0, 0, int(160 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} IS THE CHAMPION!').format(name=b['name'].upper()), 'anton', 130, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY - 40, a)
        if t > ctx.end + win_at(spec, 0.9):
            dd = ImageDraw.Draw(im)
            text_block(dd, spec.get('cta', 'Did your color stay on?'), 'archivo', W / 2, CY + 110, 900, 120, pal['fg'], start=58, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, CY + 250, 900, 140, pal['acc2'], start=50, stroke=5)
    return im
