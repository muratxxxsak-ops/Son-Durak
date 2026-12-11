"""Physics 'ball escape' race: balls bounce inside concentric rotating rings with gaps.
Every bounce plays the next note of a public-domain melody. The ball that breaks the outermost ring wins.
spec: hook, hook_say?, balls[{name,color}], rings, gap_deg, melody, win_text ("{name} WINS!"), end_window [min,max], ring_style
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, gradient

MELODIES = {
    'ode': [64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 64, 62, 62, 64, 64, 65, 67, 67, 65, 64, 62, 60, 60, 62, 64, 62, 60, 60,
            62, 62, 64, 60, 62, 64, 65, 64, 60, 62, 64, 65, 64, 62, 60, 62, 55],
    'elise': [76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 68, 71, 72, 64, 76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 72, 71, 69],
    'twinkle': [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60, 67, 67, 65, 65, 64, 64, 62, 67, 67, 65, 65, 64, 64, 62],
    'mountain': [59, 61, 62, 64, 66, 62, 66, 65, 61, 65, 64, 60, 64, 59, 61, 62, 64, 66, 62, 66, 71, 69, 66, 62, 66, 69],
    'canon': [78, 76, 74, 73, 71, 69, 71, 73, 74, 73, 71, 69, 67, 66, 67, 64, 62, 66, 69, 67, 66, 62, 66, 64, 62, 59, 62, 69, 67, 71, 69, 67],
}
CX, CY = W / 2, 1000
DT = 1 / 240

def build(spec):
    segs = [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]
    return segs

def simulate(spec, seed, record=False, tmax=70):
    r = random.Random(seed)
    nR = spec.get('rings', 8); r0 = spec.get('r0', 150); step = spec.get('ring_step', 44)
    rings = []
    for k in range(nR):
        rings.append(dict(R=r0 + k * step, ph=r.uniform(0, 2 * math.pi), w=(1 if k % 2 == 0 else -1) * r.uniform(0.7, 1.4) * spec.get('spin', 1.0),
                          g=math.radians(spec.get('gap_deg', 42)), alive=True, broke_t=None, by=None))
    br = spec.get('ball_r', 20)
    balls = []
    for i, b in enumerate(spec['balls']):
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(380, 520)
        balls.append(dict(p=np.array([CX + r.uniform(-40, 40), CY + r.uniform(-40, 40)]), v=np.array([math.cos(a) * sp, math.sin(a) * sp]), score=0, trail=[]))
    g = spec.get('gravity', 700); t = 0.0; events = []; frames = []; nextf = 0.0; end = None; winner = None
    while t < tmax:
        alive = [k for k, rg in enumerate(rings) if rg['alive']]
        if not alive and end is None: end = t
        if end is not None and t > end + 3.0: break
        for i, b in enumerate(balls):
            b['v'][1] += g * DT
            b['p'] = b['p'] + b['v'] * DT
            if not alive: continue
            rg = rings[alive[0]]; dvec = b['p'] - np.array([CX, CY]); d = math.hypot(*dvec)
            if d + br > rg['R']:
                ang = math.atan2(dvec[1], dvec[0]) - (rg['ph'] + rg['w'] * t)
                ang = (ang + math.pi) % (2 * math.pi) - math.pi
                inside_gap = abs(ang) < rg['g'] / 2 - (br / rg['R']) * 0.6
                if inside_gap:
                    if d - br > rg['R']:
                        rg['alive'] = False; rg['broke_t'] = t; rg['by'] = i; b['score'] += 1
                        events.append((t, 'break', i, alive[0]))
                        alive = alive[1:]
                        if not alive: winner = i; end = t
                else:
                    n = dvec / d; vn = b['v'] @ n
                    if vn > 0:
                        b['v'] = b['v'] - 2 * vn * n
                        sp = math.hypot(*b['v']); target = max(sp, 520) * 1.01
                        b['v'] = b['v'] / sp * min(target, 1250)
                        events.append((t, 'bounce', i, alive[0]))
                    b['p'] = np.array([CX, CY]) + n * (rg['R'] - br - 0.5)
        # ball-ball collisions
        for i in range(len(balls)):
            for j in range(i + 1, len(balls)):
                a, c = balls[i], balls[j]; dv = c['p'] - a['p']; dd = math.hypot(*dv)
                if 0 < dd < 2 * br:
                    n = dv / dd; rel = (a['v'] - c['v']) @ n
                    if rel > 0:
                        a['v'] = a['v'] - rel * n; c['v'] = c['v'] + rel * n
                    ov = 2 * br - dd; a['p'] -= n * ov / 2; c['p'] += n * ov / 2
        if record and t >= nextf - 1e-9:
            frames.append(dict(t=t, balls=[(b['p'].copy(), b['score']) for b in balls], rings=[(rg['alive'], rg['ph'] + rg['w'] * t, rg['broke_t']) for rg in rings]))
            nextf += 1 / FPS
        t += DT
    return dict(events=events, end=end, winner=winner, frames=frames, rings=rings)

def setup(ctx):
    spec = ctx.spec; lo, hi = spec.get('end_window', [24, 40])
    best = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 400):
        res = simulate(spec, s, tmax=hi + 1)
        if res['end'] and lo <= res['end'] <= hi:
            if spec.get('want_winner') is None or res['winner'] == spec['want_winner']:
                best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim_seed = best
    ctx.sim = simulate(spec, best, record=True, tmax=hi + 4)
    ctx.end = ctx.sim['end'] or hi
    ctx.total_override = ctx.end + 3.2
    ctx.trails = {}
    print('escape seed', best, 'end', round(ctx.end, 2), 'winner', spec['balls'][ctx.sim['winner']]['name'] if ctx.sim['winner'] is not None else None)
    # particles for ring breaks
    ctx.parts = []
    rr = random.Random(5)
    for (t, kind, i, k) in ctx.sim['events']:
        if kind == 'break':
            R = ctx.sim['rings'][k]['R']
            for _ in range(46):
                a = rr.uniform(0, 2 * math.pi); sp = rr.uniform(150, 600)
                ctx.parts.append((t, CX + math.cos(a) * R, CY + math.sin(a) * R, math.cos(a) * sp, math.sin(a) * sp, i, k))

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'ode')]; out = []; ni = 0; last = -1
    for (t, kind, i, k) in ctx.sim['events']:
        if kind == 'bounce':
            if t - last < 0.06: continue
            last = t
            out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.8)); ni += 1
        else:
            out.append((t, 'pop', 1.0)); out.append((t, 'boom', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

def ring_color(ctx, k, n):
    pal = ctx.pal; cols = ctx.spec.get('ring_colors')
    if cols: return tuple(cols[k % len(cols)])
    import colorsys
    h = (k / n * 0.8 + ctx.spec.get('hue0', 0.55)) % 1.0
    r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.75, 1.0); return (int(r_ * 255), int(g_ * 255), int(b_ * 255))

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal
    if id(ctx) not in _base: _base[id(ctx)] = gradient(pal['bg1'], pal['bg2'], angle=0)
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    n = len(fr['rings'])
    # glow layer (quarter res)
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    for k, (alive, rot, bt) in enumerate(fr['rings']):
        if not alive: continue
        R = ctx.sim['rings'][k]['R']; gw = math.degrees(ctx.sim['rings'][k]['g'])
        a0 = math.degrees(rot) + gw / 2; a1 = math.degrees(rot) - gw / 2 + 360
        c = ring_color(ctx, k, n)
        d.arc((CX - R, CY - R, CX + R, CY + R), a0, a1, fill=c, width=spec.get('ring_w', 9))
        gd.arc(((CX - R) / 4, (CY - R) / 4, (CX + R) / 4, (CY + R) / 4), a0, a1, fill=c, width=4)
    # particles
    for (t0, x, y, vx, vy, i, k) in ctx.parts:
        dt = t - t0
        if 0 <= dt < 1.2:
            px, py = x + vx * dt, y + vy * dt + 400 * dt * dt; s = 7 * (1 - dt / 1.2)
            c = ring_color(ctx, k, n)
            d.ellipse((px - s, py - s, px + s, py + s), fill=c)
    # balls + trails
    br = spec.get('ball_r', 20)
    for i, (p, score) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color'])
        for back in range(1, 9):
            j = fi - back * 1
            if j < 0: break
            q = ctx.sim['frames'][j]['balls'][i][0]; s = br * (1 - back / 10)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(pal['bg1'], col, 0.6 * (1 - back / 9)))
        d.ellipse((p[0] - br, p[1] - br, p[0] + br, p[1] + br), fill=col, outline=(255, 255, 255), width=3)
        gd.ellipse(((p[0] - br * 1.6) / 4, (p[1] - br * 1.6) / 4, (p[0] + br * 1.6) / 4, (p[1] + br * 1.6) / 4), fill=col)
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    from PIL import ImageChops
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(im)
    # header
    text_block(d, spec['hook'], 'anton', W / 2, 270, 760, 260, pal['fg'], start=104, stroke=6)
    if spec.get('hook_sub') and t < ctx.end:
        d.text((W / 2, 440), spec['hook_sub'], font=font('archivo', 52), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # scoreboard
    nb = len(spec['balls']); sw = min(200, (W - 60) / nb); x0 = W / 2 - sw * nb / 2
    for i, (p, score) in enumerate(fr['balls']):
        col = tuple(spec['balls'][i]['color']); x = x0 + sw * i + sw / 2
        d.ellipse((x - sw * 0.35, 1580, x - sw * 0.35 + 44, 1624), fill=col, outline=(255, 255, 255), width=3)
        d.text((x + sw * 0.18, 1602), str(score), font=font('anton', 72 if nb <= 4 else 60), fill=pal['fg'], anchor='mm')
    rings_left = sum(1 for a, _, _ in fr['rings'] if a)
    lbl = spec.get('rings_left_label', 'RINGS LEFT: {n}').format(n=rings_left)
    d.text((W / 2, 1700), lbl, font=font('archivo', 46), fill=pal['mut'], anchor='mm')
    # winner overlay
    if t >= ctx.end and ctx.sim['winner'] is not None:
        wi = ctx.sim['winner']; b = spec['balls'][wi]; a = ease_back((t - ctx.end) / 0.5)
        txt = spec.get('win_text', '{name} WINS!').format(name=b['name'].upper())
        sp = text_sprite(txt, 'anton', 150, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY, a)
        if t > ctx.end + 1.0:
            dd = ImageDraw.Draw(im)
            text_block(dd, spec.get('cta', 'Did you guess right?'), 'archivo', W / 2, CY + 170, 900, 140, pal['fg'], start=60, stroke=5)
    return im
