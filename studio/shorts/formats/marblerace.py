"""'Marble race' down a zig-zag track (Color Race family, new mechanic, 11 Dec).
Coloured balls roll down 6 sloped ramps (each ends in a drop to the next), hop over little bumps,
knock into each other, then sprint along the floor to the FINISH flag. Finish order, lead changes
and the winner all come from the simulation, never written by hand.
Every ramp landing / bump hop plays the next note of a public-domain melody; every finish pops.
spec: hook, hook_sub, hook_say, balls[{name,color}], gravity, ball_r, slope_px, bumps_per_ramp,
      melody, transpose, end_window [min,max] (winner's finish time), min_lead_changes, win_text, cta, bonus
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

DT = 1 / 240
XL, XR = 60, 1020            # walls
Y0, DY, NR = 575, 135, 6     # ramp rows (clearance under each ramp end > ball diameter)
FLOOR_Y = Y0 + NR * DY + 20  # floor (runs right -> left to the finish)
FINISH_X = 170
GAP = 120
LEAD = 1.0
SEG_R = 7

def geometry(spec, seed):
    r = random.Random(seed * 7 + 3); drop = spec.get('slope_px', 62)
    segs, bumps = [], []
    for k in range(NR):
        y = Y0 + k * DY
        if k % 2 == 0: a, b = (XL, y), (XR - GAP, y + drop)
        else: a, b = (XR, y), (XL + GAP, y + drop)
        segs.append((a, b, k))
        nb = spec.get('bumps_per_ramp', 2)
        if k > 0 and nb:
            ts = sorted(r.uniform(0.28, 0.82) for _ in range(nb))
            for tt in ts:
                bumps.append((a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt, r.choice([8, 9, 11]), k))
    segs.append(((XR, FLOOR_Y), (XL, FLOOR_Y + 10), NR))
    return segs, bumps

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def level_of(p):
    lv = 0
    for k in range(NR + 1):
        yk = Y0 + k * DY if k < NR else FLOOR_Y
        if p[1] > yk - 62: lv = k
    return lv

def progress(p):
    k = level_of(p)
    along = (p[0] - XL) if k % 2 == 0 else (XR - p[0])
    return k * 1000 + along

def simulate(spec, seed, record=False, tmax=40):
    r = random.Random(seed); n = len(spec['balls'])
    br = spec.get('ball_r', 24); g = spec.get('gravity', 1250); vmax = spec.get('vmax', 620)
    segs, bumps = geometry(spec, seed)
    order = r.sample(range(n), n)
    balls = [None] * n
    for slot, i in enumerate(order):
        # hopper start: a loose cluster above the top-left of ramp 1, so the early order is chaotic
        x = XL + br + 10 + (slot % 3) * (2 * br + 14) + r.uniform(-6, 6)
        y = Y0 - 70 - (slot // 3) * (2 * br + 10) + r.uniform(-6, 6)
        balls[i] = dict(p=np.array([x, y]), v=np.array([0.0, 0.0]), fin=None, place=None, lv=0)
    t = 0.0; events = []; frames = []; nextf = 0.0; nfin = 0; end = None; leader_hist = []
    while t < tmax:
        if end is not None and t > end + 0.01: break
        if t >= LEAD:
            for i, b in enumerate(balls):
                if b['fin'] is not None: continue
                b['v'][1] += g * DT; b['p'] = b['p'] + b['v'] * DT
                for (a, c, k) in segs:
                    ax, ay = a; cx, cy = c; ex, ey = cx - ax, cy - ay; L2 = ex * ex + ey * ey
                    u = clamp01(((b['p'][0] - ax) * ex + (b['p'][1] - ay) * ey) / L2)
                    qx, qy = ax + ex * u, ay + ey * u; dx, dy = b['p'][0] - qx, b['p'][1] - qy; d = math.hypot(dx, dy)
                    if 0 < d < br + SEG_R:
                        nrm = np.array([dx / d, dy / d]); vn = b['v'] @ nrm
                        if vn < 0:
                            if vn < -260: events.append((t, 'land', i, k))
                            b['v'] = b['v'] - (1 + 0.25) * vn * nrm
                            tang = np.array([-nrm[1], nrm[0]]); vt = b['v'] @ tang
                            b["v"] = b["v"] - tang * vt * spec.get("fric", 0.0015)
                        b['p'] = np.array([qx, qy]) + nrm * (br + SEG_R + 0.2)
                for (bx, by, rr, k) in bumps:
                    dx, dy = b['p'][0] - bx, b['p'][1] - by; d = math.hypot(dx, dy)
                    if 0 < d < br + rr:
                        nrm = np.array([dx / d, dy / d]); vn = b['v'] @ nrm
                        if vn < 0:
                            b['v'] = b['v'] - (1 + 0.55) * vn * nrm
                            b['v'][0] *= r.uniform(0.85, 1.35); b['v'][1] -= r.uniform(60, 260)
                            if vn < -120: events.append((t, 'bump', i, k))
                        b['p'] = np.array([bx, by]) + nrm * (br + rr + 0.2)
                if b['p'][0] < XL + br: b['p'][0] = XL + br; b['v'][0] = abs(b['v'][0]) * 0.45
                if b['p'][0] > XR - br: b['p'][0] = XR - br; b['v'][0] = -abs(b['v'][0]) * 0.45
                sp = math.hypot(*b['v'])
                if sp > vmax: b['v'] = b['v'] / sp * vmax
                if b['p'][1] > FLOOR_Y - 80 and b['p'][0] < FINISH_X:
                    nfin += 1; b['fin'] = t; b['place'] = nfin; events.append((t, 'finish', i, nfin))
                    if nfin == n: end = t
            live = [b for b in balls if b['fin'] is None]
            for a_i in range(len(live)):
                for c_i in range(a_i + 1, len(live)):
                    a, c = live[a_i], live[c_i]; dv = c['p'] - a['p']; dd = math.hypot(*dv)
                    if 0 < dd < 2 * br:
                        nrm = dv / dd; rel = (a['v'] - c['v']) @ nrm
                        if rel > 0: a['v'] = a['v'] - rel * nrm * 0.95; c['v'] = c['v'] + rel * nrm * 0.95
                        ov = 2 * br - dd; a['p'] -= nrm * ov / 2; c['p'] += nrm * ov / 2
            # leader by track progress (finished balls rank by place)
            ranks = sorted(range(n), key=lambda i: (-(1e9 - balls[i]['place']) if balls[i]['fin'] is not None else -progress(balls[i]['p'])))
            if not leader_hist or leader_hist[-1][1] != ranks[0]:
                leader_hist.append((t, ranks[0]))
        if record and t >= nextf - 1e-9:
            ranks = sorted(range(n), key=lambda i: ((0, balls[i]['place']) if balls[i]['fin'] is not None else (1, -progress(balls[i]['p']))))
            frames.append(dict(t=t, balls=[(b['p'].copy(), b['fin'], b['place']) for b in balls], ranks=ranks))
            nextf += 1 / FPS
        t += DT
    win = next((e[2] for e in events if e[1] == 'finish' and e[3] == 1), None)
    wt = next((e[0] for e in events if e[1] == 'finish' and e[3] == 1), None)
    return dict(events=events, end=end, winner=win, win_t=wt, frames=frames, leader_hist=leader_hist,
                places={i: b['place'] for i, b in enumerate(balls)}, segs=segs, bumps=bumps)

def setup(ctx):
    spec = ctx.spec; lo, hi = spec.get('end_window', [17, 24]); mlc = spec.get('min_lead_changes', 3)
    best = None; fallback = None
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 120):
        res = simulate(spec, s, tmax=hi + 9)
        if not res['end'] or res['win_t'] is None: continue
        lc = len([h for h in res['leader_hist'] if h[0] > LEAD + 2.0])
        if lo <= res['win_t'] <= hi and res['end'] - res['win_t'] <= 6.5:
            if fallback is None: fallback = s
            if lc >= mlc: best = s; break
    best = best or fallback or spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True, tmax=hi + 9)
    ctx.end = ctx.sim['end'] or hi
    ctx.total_override = ctx.end + win_tail(ctx.spec)
    names = sorted(ctx.sim['places'], key=lambda i: ctx.sim['places'][i] or 99)
    print('marblerace seed', best, 'win_t', round(ctx.sim['win_t'] or 0, 2), 'end', round(ctx.end, 2),
          'order', [spec['balls'][i]['name'] for i in names],
          'lead changes', len([h for h in ctx.sim['leader_hist'] if h[0] > LEAD + 2.0]))
    ctx.sim_seed = best

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'twinkle')]; out = []; ni = 0; last = -1
    for (t, kind, i, k) in ctx.sim['events']:
        if kind in ('land', 'bump'):
            if t - last < 0.09: continue
            last = t; out.append((t, f"pluck:{mel[ni % len(mel)] + ctx.spec.get('transpose', 0)}", 0.7)); ni += 1
        elif kind == 'finish':
            out.append((t, 'pop', 1.0))
            if k == 1: out.append((t, 'ding', 0.8))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

ORD = {1: '1st', 2: '2nd', 3: '3rd'}
def ordinal(n): return ORD.get(n, f'{n}th')

_base = {}
def base_img(ctx):
    if id(ctx) in _base: return _base[id(ctx)]
    pal = ctx.pal; spec = ctx.spec
    im = gradient(pal['bg1'], pal['bg2'], angle=10); d = ImageDraw.Draw(im)
    tc = tuple(spec.get('track_color', pal['acc']))
    for (a, c, k) in ctx.sim['segs']:
        d.line((a[0], a[1] + 6, c[0], c[1] + 6), fill=mix(pal['bg1'], (0, 0, 0), 0.5), width=2 * SEG_R + 2)
        d.line((a[0], a[1], c[0], c[1]), fill=tc, width=2 * SEG_R)
    for (bx, by, rr, k) in ctx.sim['bumps']:
        d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=pal['acc2'])
    d.line((XL - 4, Y0 - 40, XL - 4, FLOOR_Y + 14), fill=mix(pal['bg2'], pal['fg'], 0.4), width=6)
    d.line((XR + 4, Y0 - 40, XR + 4, FLOOR_Y + 14), fill=mix(pal['bg2'], pal['fg'], 0.4), width=6)
    # checkered finish flag
    for j in range(6):
        for q in range(2):
            c = (255, 255, 255) if (j + q) % 2 == 0 else (20, 20, 20)
            d.rectangle((FINISH_X - 14 + q * 14, FLOOR_Y - 100 + j * 14, FINISH_X + q * 14, FLOOR_Y - 86 + j * 14), fill=c)
    d.line((FINISH_X - 14, FLOOR_Y - 100, FINISH_X - 14, FLOOR_Y), fill=(255, 255, 255), width=4)
    d.text((FINISH_X + 80, FLOOR_Y - 70), 'FINISH', font=font('anton', 40), fill=pal['fg'], anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    _base[id(ctx)] = im; return im

def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; n = len(spec['balls']); br = spec.get('ball_r', 24)
    im = base_img(ctx).copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    for i, (p, fin, place) in enumerate(fr['balls']):
        if fin is not None and t - fin > 0.5: continue
        col = tuple(spec['balls'][i]['color'])
        for back in range(1, 7):
            j = fi - back
            if j < 0: break
            q = ctx.sim['frames'][j]['balls'][i][0]; s = br * (1 - back / 8)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(pal['bg1'], col, 0.5 * (1 - back / 7)))
        sc = 1.0 if fin is None else 1 - clamp01((t - fin) / 0.5)
        rr = br * sc
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=col, outline=(255, 255, 255), width=3)
        gd.ellipse(((p[0] - br * 1.6) / 4, (p[1] - br * 1.6) / 4, (p[0] + br * 1.6) / 4, (p[1] + br * 1.6) / 4), fill=col)
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.5))); d = ImageDraw.Draw(im)
    # header
    text_block(d, spec['hook'], 'anton', W / 2, 250, 760, 200, pal['fg'], start=108, stroke=6)
    if spec.get('hook_sub') and t < (ctx.sim['win_t'] or ctx.end):
        d.text((W / 2, 395), spec['hook_sub'], font=font('archivo', 48), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # progress bar = leader's progress along the track
    total_len = (NR + 1) * 1000
    lead = fr['ranks'][0]; pl = fr['balls'][lead]
    frac = 1.0 if pl[1] is not None else clamp01(progress(pl[0]) / total_len)
    d.rounded_rectangle((140, 440, W - 140, 458), radius=9, fill=mix(pal['bg1'], pal['fg'], 0.2))
    d.rounded_rectangle((140, 440, 140 + (W - 280) * frac, 458), radius=9, fill=tuple(spec['balls'][lead]['color']))
    if t >= LEAD and (ctx.sim['win_t'] is None or t < ctx.sim['win_t']):
        b = spec['balls'][lead]
        d.text((W / 2, 505), f"LEADER: {b['name'].upper()}", font=font('archivo', 44), fill=tuple(b['color']), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    elif t < LEAD:
        d.text((W / 2, 505), 'READY... GO!' if t > LEAD - 0.5 else 'READY...', font=font('archivo', 44), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # live ranking chips (position order); finished ones get their place
    cw = (W - 80) / n
    for slot, i in enumerate(fr['ranks']):
        col = tuple(spec['balls'][i]['color']); x = 40 + cw * slot + cw / 2; y = 1620
        fin = fr['balls'][i][1]
        d.ellipse((x - 36, y - 36, x + 36, y + 36), fill=col, outline=(255, 255, 255), width=4 if fin is not None else 2)
        d.text((x, y + 70), ordinal(slot + 1), font=font('archivo', 38), fill=pal['acc2'] if fin is not None else pal['mut'], anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    # first-finish flash
    wt = ctx.sim['win_t']
    if wt is not None and 0 <= t - wt < 1.3 and t < ctx.end:
        b = spec['balls'][ctx.sim['winner']]; a = ease_back((t - wt) / 0.3)
        sp = text_sprite(f"{b['name'].upper()} CROSSES FIRST!", 'anton', 84, tuple(b['color']), 8, (0, 0, 0))
        scaled_paste(im, sp, W / 2, 1500, a)
    # final card
    if t >= ctx.end and ctx.sim['winner'] is not None:
        b = spec['balls'][ctx.sim['winner']]; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25)); cy = 960
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, cy - 190, W - 70, cy + 340), radius=40, fill=(0, 0, 0, int(165 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} WINS!').format(name=b['name'].upper()), 'anton', 140, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, cy - 70, a)
        if t > ctx.end + win_at(spec, 0.9):
            dd = ImageDraw.Draw(im)
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, cy + 90, 900, 120, pal['fg'], start=58, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, cy + 240, 900, 150, pal['acc2'], start=50, stroke=5)
    return im
