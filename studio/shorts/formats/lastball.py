"""'Last ball standing' elimination race (escape family, new mechanic, 8 Dec).
Balls bounce under gravity inside ONE spinning ring with a slowly widening gap. A ball that slips
through the gap is OUT (falls away, scoreboard marks its place). The last ball still inside wins.
Every bounce plays the next note of a public-domain melody; each elimination pops.
spec: hook, hook_sub, hook_say, balls[{name,color}], R, gap0_deg, gap_grow, spin, gravity, ball_r,
      melody, transpose, end_window [min,max], first_out_min, win_text, cta, bonus, alive_label
All results (who goes out when, the winner) come from the simulation, never written by hand.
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

def gap_at(spec, t):
    return math.radians(spec.get('gap0_deg', 26) + spec.get('gap_grow', 1.4) * t)

def simulate(spec, seed, record=False, tmax=60):
    r = random.Random(seed)
    R = spec.get('R', 400); br = spec.get('ball_r', 26); g = spec.get('gravity', 900)
    ph0 = r.uniform(0, 2 * math.pi); w = spec.get('spin', 0.95) * r.choice([1, -1])
    balls = []
    for i, _ in enumerate(spec['balls']):
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(420, 560)
        balls.append(dict(p=np.array([CX + r.uniform(-120, 120), CY + r.uniform(-160, 60)]),
                          v=np.array([math.cos(a) * sp, math.sin(a) * sp]), out=None, place=None))
    t = 0.0; events = []; frames = []; nextf = 0.0; end = None; winner = None; order = []
    C = np.array([CX, CY])
    while t < tmax:
        inside = [i for i, b in enumerate(balls) if b['out'] is None]
        if end is None and len(inside) == 1:
            end = t; winner = inside[0]; events.append((t, 'win', winner))
        if end is not None and t > end + 3.6: break
        gap = gap_at(spec, t); rot = ph0 + w * t
        for i, b in enumerate(balls):
            b['v'][1] += g * DT
            b['p'] = b['p'] + b['v'] * DT
            if b['out'] is not None: continue
            dvec = b['p'] - C; d = math.hypot(*dvec)
            if d + br > R:
                ang = math.atan2(dvec[1], dvec[0]) - rot
                ang = (ang + math.pi) % (2 * math.pi) - math.pi
                if abs(ang) < gap / 2 - (br / R) * 0.6 and end is None:
                    if d - br > R:
                        b['out'] = t; order.append(i); b['place'] = len(spec['balls']) - len(order) + 1
                        events.append((t, 'out', i))
                else:
                    n = dvec / d; vn = b['v'] @ n
                    if vn > 0:
                        b['v'] = b['v'] - 2 * vn * n
                        sp = math.hypot(*b['v']); b['v'] = b['v'] / sp * min(max(sp, 560) * 1.01, 1300)
                        events.append((t, 'bounce', i))
                    b['p'] = C + n * (R - br - 0.5)
        live = [b for b in balls if b['out'] is None]
        for a_i in range(len(live)):
            for c_i in range(a_i + 1, len(live)):
                a, c = live[a_i], live[c_i]; dv = c['p'] - a['p']; dd = math.hypot(*dv)
                if 0 < dd < 2 * br:
                    n = dv / dd; rel = (a['v'] - c['v']) @ n
                    if rel > 0: a['v'] = a['v'] - rel * n; c['v'] = c['v'] + rel * n
                    ov = 2 * br - dd; a['p'] -= n * ov / 2; c['p'] += n * ov / 2
        if record and t >= nextf - 1e-9:
            frames.append(dict(t=t, rot=rot, gap=gap, balls=[(b['p'].copy(), b['out']) for b in balls]))
            nextf += 1 / FPS
        t += DT
    return dict(events=events, end=end, winner=winner, frames=frames, order=order,
                places={i: b['place'] for i, b in enumerate(balls)})

def setup(ctx):
    spec = ctx.spec; lo, hi = spec.get('end_window', [22, 28]); fmin = spec.get('first_out_min', 3.5)
    best = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 600):
        res = simulate(spec, s, tmax=hi + 1)
        outs = [e[0] for e in res['events'] if e[1] == 'out']
        if res['end'] and lo <= res['end'] <= hi and outs and outs[0] >= fmin:
            # spread the eliminations out: no two outs closer than 1.2 s
            if all(b - a >= 1.2 for a, b in zip(outs, outs[1:])):
                best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True, tmax=hi + 4)
    ctx.end = ctx.sim['end'] or hi
    ctx.total_override = ctx.end + win_tail(ctx.spec)
    names = [spec['balls'][i]['name'] for i in ctx.sim['order']]
    print('lastball seed', best, 'end', round(ctx.end, 2), 'out order', names,
          'winner', spec['balls'][ctx.sim['winner']]['name'] if ctx.sim['winner'] is not None else None)
    ctx.parts = []; rr = random.Random(7)
    for (t, kind, i) in ctx.sim['events']:
        if kind == 'out':
            fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); p = ctx.sim['frames'][fi]['balls'][i][0]
            for _ in range(36):
                a = rr.uniform(0, 2 * math.pi); sp = rr.uniform(120, 520)
                ctx.parts.append((t, p[0], p[1], math.cos(a) * sp, math.sin(a) * sp, i))

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'mountain')]; out = []; ni = 0; last = -1
    for (t, kind, i) in ctx.sim['events']:
        if kind == 'bounce':
            if t - last < 0.07: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.75)); ni += 1
        elif kind == 'out':
            out.append((t, 'pop', 1.0)); out.append((t, 'buzz', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

ORD = {1: '1st', 2: '2nd', 3: '3rd'}
def ordinal(n): return ORD.get(n, f'{n}th')

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal
    if id(ctx) not in _base: _base[id(ctx)] = gradient(pal['bg1'], pal['bg2'], angle=15)
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    R = spec.get('R', 400); br = spec.get('ball_r', 26)
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    gw = math.degrees(fr['gap']); rot = math.degrees(fr['rot'])
    a0 = rot + gw / 2; a1 = rot - gw / 2 + 360
    rc = tuple(spec.get('ring_color', pal['acc']))
    for k, (rad, wd) in enumerate([(R + 16, 4), (R, 12)]):
        d.arc((CX - rad, CY - rad, CX + rad, CY + rad), a0, a1, fill=rc if k else mix(pal['bg1'], rc, 0.45), width=wd)
    gd.arc(((CX - R) / 4, (CY - R) / 4, (CX + R) / 4, (CY + R) / 4), a0, a1, fill=rc, width=4)
    # gap markers (little danger ticks at the gap edges)
    for ed in (a0, a1):
        ra = math.radians(ed)
        x1, y1 = CX + math.cos(ra) * (R - 22), CY + math.sin(ra) * (R - 22)
        x2, y2 = CX + math.cos(ra) * (R + 30), CY + math.sin(ra) * (R + 30)
        d.line((x1, y1, x2, y2), fill=pal['acc2'], width=8)
    for (t0, x, y, vx, vy, i) in ctx.parts:
        dt = t - t0
        if 0 <= dt < 1.0:
            px, py = x + vx * dt, y + vy * dt + 500 * dt * dt; s = 8 * (1 - dt)
            d.ellipse((px - s, py - s, px + s, py + s), fill=tuple(spec['balls'][i]['color']))
    for i, (p, out) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color'])
        if out is not None:
            if t - out > 1.4 or p[1] > H + 60: continue
            col = mix(col, pal['bg1'], clamp01((t - out) / 1.4))
        for back in range(1, 8):
            j = fi - back
            if j < 0: break
            q = ctx.sim['frames'][j]['balls'][i][0]; s = br * (1 - back / 9)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(pal['bg1'], col, 0.55 * (1 - back / 8)))
        d.ellipse((p[0] - br, p[1] - br, p[0] + br, p[1] + br), fill=col, outline=(255, 255, 255), width=3)
        if out is None:
            gd.ellipse(((p[0] - br * 1.6) / 4, (p[1] - br * 1.6) / 4, (p[0] + br * 1.6) / 4, (p[1] + br * 1.6) / 4), fill=col)
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.5))); d = ImageDraw.Draw(im)
    # "OUT!" flash next to the ring
    for (t0, kind, i) in ctx.sim['events']:
        if kind == 'out' and 0 <= t - t0 < 1.1:
            b = spec['balls'][i]; a = ease_back((t - t0) / 0.35)
            sp = text_sprite(f"{b['name'].upper()} OUT!", 'anton', 96, tuple(b['color']), 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, CY - R - 70, a)
    # header (on screen from frame 0)
    text_block(d, spec['hook'], 'anton', W / 2, 250, 780, 230, pal['fg'], start=110, stroke=6)
    if spec.get('hook_sub') and t < ctx.end:
        d.text((W / 2, 400), spec['hook_sub'], font=font('archivo', 50), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # progress bar: balls eliminated so far
    nb = len(spec['balls']); nout = sum(1 for _, o in fr['balls'] if o is not None)
    bx0, bx1 = 140, W - 140
    d.rounded_rectangle((bx0, 455, bx1, 475), radius=10, fill=mix(pal['bg1'], pal['fg'], 0.18))
    d.rounded_rectangle((bx0, 455, bx0 + (bx1 - bx0) * nout / max(1, nb - 1), 475), radius=10, fill=pal['acc2'])
    # scoreboard: one chip per ball, eliminated ones crossed with their place
    cw = (W - 80) / nb
    for i, (p, out) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color']); x = 40 + cw * i + cw / 2; y = 1600
        dead = out is not None
        d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=mix(col, (40, 40, 40), 0.7) if dead else col, outline=(255, 255, 255), width=3)
        if dead:
            d.line((x - 24, y - 24, x + 24, y + 24), fill=(255, 255, 255), width=7)
            d.line((x - 24, y + 24, x + 24, y - 24), fill=(255, 255, 255), width=7)
            d.text((x, y + 66), ordinal(ctx.sim['places'][i]), font=font('archivo', 38), fill=pal['mut'], anchor='mm')
    alive = nb - nout
    d.text((W / 2, 1735), spec.get('alive_label', 'STILL IN: {n}').format(n=alive), font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    # winner + CTA + bonus
    if t >= ctx.end and ctx.sim['winner'] is not None:
        b = spec['balls'][ctx.sim['winner']]; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, CY - 170, W - 70, CY + 340), radius=40, fill=(0, 0, 0, int(150 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} SURVIVES!').format(name=b['name'].upper()), 'anton', 140, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY - 40, a)
        if t > ctx.end + win_at(spec, 0.9):
            dd = ImageDraw.Draw(im)
            text_block(dd, spec.get('cta', 'Did your color survive?'), 'archivo', W / 2, CY + 110, 900, 120, pal['fg'], start=58, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, CY + 250, 900, 140, pal['acc2'], start=50, stroke=5)
    return im
