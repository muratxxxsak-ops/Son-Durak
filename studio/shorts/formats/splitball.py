"""'x2 Clone Race' (Color Race family, new mechanic, 15 Dec).
Each color starts with ONE ball inside a round zero-gravity arena dotted with glowing "x2" pads.
A ball that touches a charged x2 pad clones itself (one new ball of the same color shoots out the other way);
the pad then goes dark and recharges for a moment. Balls bounce off the wall and off each other.
The first color to reach `target` balls wins. Live ball counts per color, leader label, lead-change flashes.
spec: hook, hook_sub, hook_say, balls[{name,color}], R, br, speed, pads (count), pad_r, recharge, target,
      end_window [a,b], min_lead_changes, photo_finish (max count gap of runner-up), melody, transpose,
      win_text, cta, bonus
Every clone, every bounce and the winner come from the simulation, never written by hand.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, FPS, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES
from formats.common import win_tail, win_at

CX, CY = W / 2, 1010
DT = 1 / 120

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def pad_layout(spec):
    R = spec.get('R', 420); n = spec.get('pads', 7); out = [(CX, CY)]
    for k in range(n - 1):
        a = 2 * math.pi * k / (n - 1) - math.pi / 2
        out.append((CX + 0.56 * R * math.cos(a), CY + 0.56 * R * math.sin(a)))
    return out

def spike_layout(spec):
    R = spec.get('R', 420); n = spec.get('spikes', 0); m = spec.get('pads', 7) - 1
    return [(CX + 0.84 * R * math.cos(2 * math.pi * (k + 0.5) / n - math.pi / 2 + math.pi / max(m, 1)),
             CY + 0.84 * R * math.sin(2 * math.pi * (k + 0.5) / n - math.pi / 2 + math.pi / max(m, 1))) for k in range(n)]

def simulate(spec, seed, record=False, tmax=32.0):
    r = random.Random(seed)
    R = spec.get('R', 420); br = spec.get('br', 15); sp0 = spec.get('speed', 520); target = spec.get('target', 20)
    pads = pad_layout(spec); pr = spec.get('pad_r', 30); rech = spec.get('recharge', 0.9)
    nc = len(spec['balls'])
    P = []; V = []; C = []
    for i in range(nc):
        a = 2 * math.pi * i / nc + math.pi / 4 + r.uniform(-0.2, 0.2)
        P.append([CX + 0.85 * R * math.cos(a) * 0.9, CY + 0.85 * R * math.sin(a) * 0.9])
        ang = r.uniform(0, 2 * math.pi); V.append([sp0 * math.cos(ang), sp0 * math.sin(ang)]); C.append(i)
    P = np.array(P, float); V = np.array(V, float); C = np.array(C, int)
    born = [0.0] * nc
    pad_ready = [0.0] * len(pads); spikes = spike_layout(spec); sr = spec.get('spike_r', 26); spike_ready = [0.0] * len(spikes)
    counts = [1] * nc; t = 0.0; events = []; frames = []; nextf = 0.0; count_log = []; winner = None; end = None
    while t < tmax:
        P += V * DT
        n = len(P)
        # ball-ball
        if n > 1:
            d = P[:, None, :] - P[None, :, :]; dist = np.sqrt((d ** 2).sum(-1)) + np.eye(n) * 1e6
            ii, jj = np.where(np.triu(dist < 2 * br, 1))
            for i, j in zip(ii, jj):
                dx, dy = P[j] - P[i]; dd = math.hypot(dx, dy) or 1e-6; nx, ny = dx / dd, dy / dd
                ov = 2 * br - dd
                P[i] -= (nx * ov / 2, ny * ov / 2); P[j] += (nx * ov / 2, ny * ov / 2)
                rv = (V[j][0] - V[i][0]) * nx + (V[j][1] - V[i][1]) * ny
                if rv < 0:
                    V[i] += (rv * nx, rv * ny); V[j] -= (rv * nx, rv * ny)
                    if C[i] != C[j]: events.append((t, 'hit', int(i), int(j)))
        # walls
        dx = P[:, 0] - CX; dy = P[:, 1] - CY; dist = np.hypot(dx, dy) + 1e-6
        out = np.where(dist + br > R)[0]
        for i in out:
            nx, ny = dx[i] / dist[i], dy[i] / dist[i]
            P[i] = (CX + nx * (R - br), CY + ny * (R - br))
            vn = V[i][0] * nx + V[i][1] * ny
            if vn > 0:
                V[i] -= (2 * vn * nx, 2 * vn * ny)
                jit = r.uniform(-0.12, 0.12); ca, sa = math.cos(jit), math.sin(jit)
                V[i] = (V[i][0] * ca - V[i][1] * sa, V[i][0] * sa + V[i][1] * ca)
        # keep speed constant (zero gravity, no energy loss)
        s = np.hypot(V[:, 0], V[:, 1]) + 1e-6; V *= (sp0 / s)[:, None]
        # x2 pads
        newP = []; newV = []; newC = []
        for k, (px, py) in enumerate(pads):
            if t < pad_ready[k]: continue
            dd = np.hypot(P[:, 0] - px, P[:, 1] - py)
            hit = np.where(dd < pr + br)[0]
            hit = [h for h in hit if t - born[h] > 0.35]
            if not hit: continue
            h = int(hit[0]); c = int(C[h])
            if counts[c] >= target: continue
            nx, ny = (P[h][0] - px) / (dd[h] or 1), (P[h][1] - py) / (dd[h] or 1)
            # the original bounces off the pad, the clone shoots out the mirrored way
            vn = V[h][0] * nx + V[h][1] * ny
            if vn < 0: V[h] -= (2 * vn * nx, 2 * vn * ny)
            tx, ty = -ny, nx
            vt = V[h][0] * tx + V[h][1] * ty
            cv = (V[h][0] - 2 * vt * tx, V[h][1] - 2 * vt * ty)
            newP.append((px + nx * (pr + br + 2) - tx * 2 * br, py + ny * (pr + br + 2) - ty * 2 * br)); newV.append(cv); newC.append(c)
            counts[c] += 1; pad_ready[k] = t + rech
            events.append((t, 'clone', c, k))
            if counts[c] >= target and winner is None: winner = c; end = t
        # -1 spikes: pop one ball (a color never drops below 1)
        kill = []
        for k, (px, py) in enumerate(spikes):
            if t < spike_ready[k]: continue
            dd = np.hypot(P[:, 0] - px, P[:, 1] - py)
            hit = [h for h in np.where(dd < sr + br)[0] if t - born[h] > 0.35 and h not in kill]
            if not hit: continue
            h = int(hit[0]); c = int(C[h])
            if counts[c] <= 1 or counts[c] >= target: continue
            kill.append(h); counts[c] -= 1; spike_ready[k] = t + spec.get('spike_recharge', 0.6)
            events.append((t, 'pop', c, k))
        if kill:
            keep = np.ones(len(P), bool); keep[kill] = False
            P = P[keep]; V = V[keep]; C = C[keep]; born = [b for b, kk in zip(born, keep) if kk]
        if newP:
            P = np.vstack([P, np.array(newP)]); V = np.vstack([V, np.array(newV)]); C = np.concatenate([C, np.array(newC, int)])
            born += [t] * len(newP)
        if t >= nextf - 1e-9:
            count_log.append((t, list(counts)))
            if record: frames.append(dict(t=t, P=P.copy(), C=C.copy(), pads=[t >= x for x in pad_ready], spikes=[t >= x for x in spike_ready], counts=list(counts)))
            nextf += 1 / FPS
        t += DT
        if winner is not None:
            if record: frames.append(dict(t=t, P=P.copy(), C=C.copy(), pads=[t >= x for x in pad_ready], spikes=[t >= x for x in spike_ready], counts=list(counts)))
            break
    leaders = []
    for tt, cs in count_log:
        m = max(cs)
        if sum(1 for x in cs if x == m) == 1:
            ld = cs.index(m)
            if not leaders or leaders[-1][1] != ld: leaders.append((tt, ld))
    stable = []
    for k, (tt, ld) in enumerate(leaders):
        nxt = leaders[k + 1][0] if k + 1 < len(leaders) else (end or t) + 1
        if nxt - tt >= 0.8 and (not stable or stable[-1][1] != ld): stable.append((tt, ld))
    return dict(winner=winner, end=end, stable=stable, events=events, frames=frames, final=list(counts))

def setup(ctx):
    spec = ctx.spec; best = None; lo, hi = spec.get('end_window', [17, 24])
    for s in range(spec.get('seed', 1), spec.get('seed', 1) + 400):
        res = simulate(spec, s)
        if res['winner'] is None or not (lo <= res['end'] <= hi): continue
        lc = [x for x in res['stable'] if x[0] > 2.0]
        second = sorted(res['final'], reverse=True)[1]
        if len(lc) >= spec.get('min_lead_changes', 2) and spec['target'] - second <= spec.get('photo_finish', 2) and \
                res['stable'] and res['stable'][-1][1] == res['winner'] and res['stable'][-1][0] > 0.5 * res['end']:
            best = s; break
    if best is None: best = spec.get('seed', 1)
    ctx.sim = simulate(spec, best, record=True)
    ctx.end = ctx.sim['end'] or 22.0; ctx.total_override = ctx.end + win_tail(ctx.spec); ctx.seed_used = best
    names = [b['name'] for b in spec['balls']]
    print('splitball seed', best, 'end', round(ctx.end, 2), 'winner', names[ctx.sim['winner']] if ctx.sim['winner'] is not None else None,
          'final', dict(zip(names, ctx.sim['final'])), 'stable lead changes', [(round(t, 1), names[l]) for t, l in ctx.sim['stable']])

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'twinkle')]; out = []; ni = 0; last = -1; lasthit = -1
    for (t, kind, a, b) in ctx.sim['events']:
        if t > ctx.end: break
        if kind == 'clone':
            if t - last < 0.05: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 12)}", 0.6)); ni += 1
        elif kind == 'pop':
            out.append((t, 'pop', 0.5))
        elif t - lasthit > 0.3:
            lasthit = t; out.append((t, 'pop', 0.18))
    for (t, ld) in ctx.sim['stable'][1:]: out.append((t, 'whoosh', 0.35))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; R = spec.get('R', 420); br = spec.get('br', 15); pr = spec.get('pad_r', 30); target = spec['target']
    cols = [tuple(b['color']) for b in spec['balls']]; names = [b['name'] for b in spec['balls']]
    pads = pad_layout(spec)
    if id(ctx) not in _base:
        base = gradient(pal['bg1'], pal['bg2'], angle=25).convert('RGBA')
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((CX - R - 14, CY - R + 4, CX + R + 26, CY + R + 34), fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(16)); base = Image.alpha_composite(base, sh).convert('RGB')
        d0 = ImageDraw.Draw(base)
        d0.ellipse((CX - R - 14, CY - R - 14, CX + R + 14, CY + R + 14), fill=(255, 255, 255))
        d0.ellipse((CX - R, CY - R, CX + R, CY + R), fill=tuple(spec.get('arena', [14, 20, 34])))
        _base[id(ctx)] = base
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    fi = min(int(t * FPS), len(ctx.sim['frames']) - 1); fr = ctx.sim['frames'][fi]
    padc = tuple(spec.get('pad_color', [255, 214, 10]))
    for k, (px, py) in enumerate(pads):
        on = fr['pads'][k]
        if on:
            d.ellipse((px - pr - 6, py - pr - 6, px + pr + 6, py + pr + 6), fill=mix(padc, (255, 255, 255), 0.5))
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=padc)
            d.text((px, py + 1), 'x2', font=font('anton', 34), fill=(20, 20, 30), anchor='mm')
        else:
            d.ellipse((px - pr, py - pr, px + pr, py + pr), outline=(90, 95, 120), width=4, fill=(40, 44, 60))
            d.text((px, py + 1), 'x2', font=font('anton', 30), fill=(90, 95, 120), anchor='mm')
    sr = spec.get('spike_r', 26)
    for k, (px, py) in enumerate(spike_layout(spec)):
        on = fr['spikes'][k]; col = (255, 50, 60) if on else (70, 50, 60)
        pts = []
        for q in range(16):
            rr = sr + (9 if q % 2 == 0 else -2); a = q * math.pi / 8 + t * 2
            pts.append((px + rr * math.cos(a), py + rr * math.sin(a)))
        d.polygon(pts, fill=col)
        d.text((px, py + 1), '-1', font=font('anton', 28), fill=(255, 255, 255) if on else (120, 100, 110), anchor='mm')
    for (x, y), c in zip(fr['P'], fr['C']):
        d.ellipse((x - br - 3, y - br - 3, x + br + 3, y + br + 3), fill=(255, 255, 255))
        d.ellipse((x - br, y - br, x + br, y + br), fill=cols[c])
    # header (from frame 0)
    text_block(d, spec['hook'], 'anton', W / 2, 290, 760, 210, pal['fg'], start=100, stroke=6)
    if t < ctx.end:
        d.text((W / 2, 440), spec.get('hook_sub', 'PICK YOUR COLOR NOW!'), font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    # count bars: race to target
    cs = fr['counts']; m = max(cs); lead = cs.index(m) if sum(1 for x in cs if x == m) == 1 else None
    y = 1500; rowh = 56; bx0, bx1 = 300, 840
    for i in range(len(cols)):
        yy = y + i * rowh; p = clamp01(cs[i] / target)
        d.ellipse((90, yy - 18, 126, yy + 18), fill=cols[i], outline=(255, 255, 255), width=3)
        d.text((140, yy), names[i].upper(), font=font('archivo', 32), fill=pal['fg'], anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
        d.rounded_rectangle((bx0, yy - 15, bx1, yy + 15), radius=15, fill=(0, 0, 0))
        d.rounded_rectangle((bx0 + 3, yy - 12, bx0 + 3 + (bx1 - bx0 - 6) * p, yy + 12), radius=12, fill=cols[i])
        d.text((bx1 + 24, yy), f'{cs[i]}/{target}', font=font('anton', 44 if i == lead else 36), fill=cols[i] if i == lead else pal['fg'], anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
    if t < ctx.end:
        lab = f'MOST BALLS: {names[lead].upper()}' if lead is not None else 'TIED!'
        d.text((W / 2, 1758), lab, font=font('archivo', 46), fill=cols[lead] if lead is not None else pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    for (t0, ld) in ctx.sim['stable'][1:]:
        if 0 <= t - t0 < 0.9 and t < ctx.end:
            a = ease_back((t - t0) / 0.3) * (1 if t - t0 < 0.7 else clamp01((0.9 - (t - t0)) / 0.2))
            sp = text_sprite(f'{names[ld].upper()} TAKES THE LEAD!', 'anton', 74, cols[ld], 8, (0, 0, 0))
            scaled_paste(im, sp, W / 2, CY - R - 40, a)
    if t >= ctx.end:
        wnr = ctx.sim['winner']; a = ease_back((t - ctx.end) / win_at(spec, 0.5, 0.25))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, CY - 330, W - 70, CY + 330), radius=40, fill=(0, 0, 0, int(180 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} WINS!').format(name=names[wnr].upper()), 'anton', 120, cols[wnr], 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, CY - 200, a)
        dd = ImageDraw.Draw(im)
        if t > ctx.end + win_at(spec, 0.6):
            dd.text((W / 2, CY - 80), f'FIRST TO {target} BALLS', font=font('archivo', 54), fill=(255, 255, 255), anchor='mm')
        if t > ctx.end + win_at(spec, 0.9):
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, CY + 40, 880, 110, pal['fg'], start=54, stroke=5)
            if spec.get('bonus') and win_tail(spec) > 2.5:
                text_block(dd, spec['bonus'], 'archivo', W / 2, CY + 190, 880, 130, pal['acc'], start=46, stroke=5)
    return im
