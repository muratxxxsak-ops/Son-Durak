"""'Every Bounce Makes It Bigger' race (Color Race family, new mechanic, 14 Dec).
Balls bounce under gravity inside a round arena. Every time a ball hits the arena wall it grows a little.
Balls also bump into each other (mass grows with size), so a big ball can bully small ones away from the wall.
The first color to reach the target size (100%) wins. Live size bars, leader label, lead-change flashes.
spec: hook, hook_sub, hook_say, balls[{name,color}], R, r0, target, grow, gravity, vmin, vmax,
      end_window [a,b], min_lead_changes, photo_finish (max size gap of runner-up in grow steps),
      melody, transpose, win_text, cta, bonus
Everything (every bounce, every growth step, the winner) comes from the simulation, never written by hand.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

CX, CY = W / 2, 1000
DT = 1 / 240

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def simulate(spec, seed, record=False, tmax=30.0):
    r = random.Random(seed)
    R = spec.get('R', 420); r0 = spec.get('r0', 32); target = spec.get('target', 118); grow = spec.get('grow', 3.0)
    g = spec.get('gravity', 1400); vmin = spec.get('vmin', 650); vmax = spec.get('vmax', 1500)
    n = len(spec['balls']); balls = []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.25, 0.25); rr = R * 0.45
        ang = r.uniform(0, 2 * math.pi); sp = r.uniform(500, 800)
        balls.append(dict(p=[CX + rr * math.cos(a), CY - 60 + rr * math.sin(a) * 0.6], v=[sp * math.cos(ang), sp * math.sin(ang)], r=float(r0), hits=0))
    t = 0.0; events = []; frames = []; nextf = 0.0; size_log = []; winner = None; end = None
    while t < tmax:
        for b in balls:
            b['v'][1] += g * DT
            b['p'][0] += b['v'][0] * DT; b['p'][1] += b['v'][1] * DT
        # ball-ball collisions (mass ~ area)
        for i in range(n):
            for j in range(i + 1, n):
                A, B = balls[i], balls[j]
                dx = B['p'][0] - A['p'][0]; dy = B['p'][1] - A['p'][1]; dist = math.hypot(dx, dy) or 1e-6
                ov = A['r'] + B['r'] - dist
                if ov > 0:
                    nx, ny = dx / dist, dy / dist; ma, mb = A['r'] ** 2, B['r'] ** 2
                    A['p'][0] -= nx * ov * mb / (ma + mb); A['p'][1] -= ny * ov * mb / (ma + mb)
                    B['p'][0] += nx * ov * ma / (ma + mb); B['p'][1] += ny * ov * ma / (ma + mb)
                    rv = (B['v'][0] - A['v'][0]) * nx + (B['v'][1] - A['v'][1]) * ny
                    if rv < 0:
                        jj = 2 * rv / (ma + mb)
                        A['v'][0] += jj * mb * nx; A['v'][1] += jj * mb * ny
                        B['v'][0] -= jj * ma * nx; B['v'][1] -= jj * ma * ny
                        events.append((t, 'hit', i, j))
        # wall bounces: each one grows the ball
        for i, b in enumerate(balls):
            dx = b['p'][0] - CX; dy = b['p'][1] - CY; dist = math.hypot(dx, dy) or 1e-6
            if dist + b['r'] > R:
                nx, ny = dx / dist, dy / dist
                b['p'][0] = CX + nx * (R - b['r']); b['p'][1] = CY + ny * (R - b['r'])
                vn = b['v'][0] * nx + b['v'][1] * ny
                if vn > 0:
                    b['v'][0] -= 2 * vn * nx; b['v'][1] -= 2 * vn * ny
                    jit = r.uniform(-0.09, 0.09); ca, sa = math.cos(jit), math.sin(jit)
                    vx, vy = b['v'][0] * ca - b['v'][1] * sa, b['v'][0] * sa + b['v'][1] * ca
                    s = math.hypot(vx, vy) or 1.0; k = min(vmax, max(vmin, s)) / s
                    b['v'][0], b['v'][1] = vx * k, vy * k
                    if vn > 120:  # a real bounce, not a ball resting/rolling on the wall
                        b['r'] = min(target, b['r'] + grow); b['hits'] += 1
                        events.append((t, 'bounce', i, None))
                        if b['r'] >= target and winner is None: winner = i; end = t
        if t >= nextf - 1e-9:
            sizes = [b['r'] for b in balls]
            size_log.append((t, sizes))
            if record: frames.append(dict(t=t, balls=[(b['p'][0], b['p'][1], b['r']) for b in balls]))
            nextf += 1 / FPS
        t += DT
        if winner is not None:
            if record: frames.append(dict(t=t, balls=[(b['p'][0], b['p'][1], b['r']) for b in balls]))
            break
    if winner is None:
        return dict(winner=None, end=None, stable=[], events=events, frames=frames, final=[b['r'] for b in balls])
    leaders = []
    for tt, sz in size_log:
        m = max(sz)
        if sum(1 for x in sz if x == m) == 1:
            ld = sz.index(m)
            if not leaders or leaders[-1][1] != ld: leaders.append((tt, ld))
    stable = []
    for k, (tt, ld) in enumerate(leaders):
        nxt = leaders[k + 1][0] if k + 1 < len(leaders) else end + 1
        if nxt - tt >= 0.8 and (not stable or stable[-1][1] != ld): stable.append((tt, ld))
    final = [b['r'] for b in balls]
    return dict(winner=winner, end=end, stable=stable, events=events, frames=frames, final=final)

def setup(ctx):
    spec = ctx.spec; best = None
    lo, hi = spec.get('end_window', [16, 22]); r0 = spec.get('r0', 32); target = spec.get('target', 118); grow = spec.get('grow', 3.0)
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 600):
        res = simulate(spec, s)
        if res['winner'] is None or not (lo <= res['end'] <= hi): continue
        lc = [x for x in res['stable'] if x[0] > 2.0]
        second = sorted(res['final'], reverse=True)[1]
        if len(lc) >= spec.get('min_lead_changes', 2) and target - second <= spec.get('photo_finish', 2) * grow and \
                res['stable'] and res['stable'][-1][1] == res['winner'] and res['stable'][-1][0] > 0.5 * res['end']:
            best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True)
    ctx.end = ctx.sim['end'] or 20.0; ctx.total_override = ctx.end + win_tail(ctx.spec); ctx.seed_used = best
    names = [b['name'] for b in spec['balls']]
    pct = lambda x: round(100 * (x - r0) / (target - r0))
    print('growball seed', best, 'end', round(ctx.end, 2), 'winner', names[ctx.sim['winner']] if ctx.sim['winner'] is not None else None,
          'final %', dict(zip(names, [pct(x) for x in ctx.sim['final']])),
          'stable lead changes', [(round(t, 1), names[l]) for t, l in ctx.sim['stable']])

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'elise')]; out = []; ni = 0; last = -1; lasthit = -1
    for (t, kind, i, j) in ctx.sim['events']:
        if t > ctx.end: break
        if kind == 'bounce':
            if t - last < 0.06: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.6)); ni += 1
        elif t - lasthit > 0.25:
            lasthit = t; out.append((t, 'pop', 0.25))
    for (t, ld) in ctx.sim['stable'][1:]: out.append((t, 'whoosh', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; R = spec.get('R', 420); r0 = spec.get('r0', 32); target = spec.get('target', 118)
    cols = [tuple(b['color']) for b in spec['balls']]; names = [b['name'] for b in spec['balls']]
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=-30).convert('RGBA')
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((CX - R - 14, CY - R + 4, CX + R + 26, CY + R + 34), fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(16)); base = Image.alpha_composite(base, sh).convert('RGB')
        d0 = ImageDraw.Draw(base)
        d0.ellipse((CX - R - 14, CY - R - 14, CX + R + 14, CY + R + 14), fill=(255, 255, 255))
        d0.ellipse((CX - R, CY - R, CX + R, CY + R), fill=tuple(spec.get('arena', [16, 18, 30])))
        # faint target-size ghost circle in the arena centre
        d0.ellipse((CX - target, CY - target, CX + target, CY + target), outline=(90, 95, 120), width=4)
        d0.text((CX, CY), 'TARGET SIZE', font=font('archivo', 30), fill=(90, 95, 120), anchor='mm')
        _base[id(ctx)] = base
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    order = sorted(range(len(fr['balls'])), key=lambda i: fr['balls'][i][2])
    for i in order:
        x, y, br = fr['balls'][i]
        d.ellipse((x - br - 4, y - br - 4, x + br + 4, y + br + 4), fill=(255, 255, 255))
        d.ellipse((x - br, y - br, x + br, y + br), fill=cols[i])
        hl = br * 0.45
        d.ellipse((x - br * 0.55 - hl / 2, y - br * 0.55 - hl / 2, x - br * 0.55 + hl / 2, y - br * 0.55 + hl / 2), fill=mix(cols[i], (255, 255, 255), 0.6))
        if br > 46:
            d.text((x, y), f'{round(100 * (br - r0) / (target - r0))}%', font=font('anton', int(br * 0.55)), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    # header (from frame 0)
    text_block(d, spec['hook'], 'anton', W / 2, 290, 740, 210, pal['fg'], start=100, stroke=6)
    if t < ctx.end:
        d.text((W / 2, 440), spec.get('hook_sub', 'PICK YOUR COLOR NOW!'), font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # size bars: race to 100%
    sizes = [b[2] for b in fr['balls']]; m = max(sizes)
    lead = sizes.index(m) if sum(1 for x in sizes if x == m) == 1 else None
    y = 1478; rowh = 56; bx0, bx1 = 300, 860
    for i in range(len(cols)):
        yy = y + i * rowh; p = clamp01((sizes[i] - r0) / (target - r0))
        d.ellipse((90, yy - 18, 126, yy + 18), fill=cols[i], outline=(255, 255, 255), width=3)
        d.text((140, yy), names[i].upper(), font=font('archivo', 32), fill=pal['fg'], anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
        d.rounded_rectangle((bx0, yy - 15, bx1, yy + 15), radius=15, fill=(0, 0, 0))
        if p > 0.02: d.rounded_rectangle((bx0 + 3, yy - 12, bx0 + 3 + (bx1 - bx0 - 6) * p, yy + 12), radius=12, fill=cols[i])
        d.text((bx1 + 24, yy), f'{round(100 * p)}%', font=font('anton', 46 if i == lead else 38), fill=cols[i] if i == lead else pal['fg'], anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
    if t < ctx.end:
        lab = f'BIGGEST: {names[lead].upper()}' if lead is not None else 'TIED!'
        d.text((W / 2, 1735), lab, font=font('archivo', 46), fill=cols[lead] if lead is not None else pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    for (t0, ld) in ctx.sim['stable'][1:]:
        if 0 <= t - t0 < 0.9 and t < ctx.end:
            a = ease_back((t - t0) / 0.3) * (1 if t - t0 < 0.7 else clamp01((0.9 - (t - t0)) / 0.2))
            sp = text_sprite(f'{names[ld].upper()} TAKES THE LEAD!', 'anton', 74, cols[ld], 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, CY - R + 90, a)
    if t >= ctx.end:
        wnr = ctx.sim['winner']; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, CY - 330, W - 70, CY + 330), radius=40, fill=(0, 0, 0, int(180 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} WINS!').format(name=names[wnr].upper()), 'anton', 120, cols[wnr], 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY - 200, a)
        dd = ImageDraw.Draw(im)
        if t > ctx.end + win_at(spec, 0.6):
            dd.text((W / 2, CY - 80), 'FIRST TO 100%', font=font('archivo', 54), fill=(255, 255, 255), anchor='mm')
        if t > ctx.end + win_at(spec, 0.9):
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, CY + 40, 880, 110, pal['fg'], start=54, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, CY + 190, 880, 130, pal['acc'], start=46, stroke=5)
    return im
