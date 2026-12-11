"""'Plinko drop' points race (escape family, new mechanic, 9 Dec).
5 coloured balls fall together through a peg board into 9 scored bins. 3 drops; points add up on a
scoreboard; highest total wins. Every peg hit plays the next note of a public-domain melody, every
landing pops with a floating "+N". All landings, totals and the winner come from the simulation.
spec: hook, hook_sub, hook_say, balls[{name,color}], bins[values], rounds, gravity, ball_r, melody,
      transpose, round_window [min,max] (settle time per drop), want_comeback, want_jackpot (top bin hit at least once), win_text, cta, bonus
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import W, H, FPS, font, mix, clamp01, ease_back, ease_out, text_block, text_sprite, scaled_paste, gradient
from formats.escape import MELODIES

DT = 1 / 240
X0, X1 = 66, 1014            # board walls
PEG_R = 9
ROWS, ROW_Y0, ROW_DY = 10, 640, 78
BIN_TOP, BIN_FLOOR = 1430, 1560
START_Y = 560
LEAD = 0.9                  # first drop starts here (board + balls on screen from frame 0)
HOLD = 1.1                  # pause after a drop settles before the next one

def pegs():
    out = []
    for r in range(ROWS):
        y = ROW_Y0 + r * ROW_DY
        xs = [140 + k * 100 for k in range(9)] if r % 2 == 0 else [190 + k * 100 for k in range(8)]
        out += [(x, y) for x in xs]
    return out
PEGS = pegs()
NB = 9
def bin_of(x): return int(clamp01((x - X0) / (X1 - X0)) * NB - 1e-9)
def bin_cx(b): return X0 + (b + 0.5) * (X1 - X0) / NB

def build(spec):
    return [dict(kind='sim', say=spec.get('hook_say'), min=1.0, pad=0)]

def start_xs(r, n):
    offs = [-124, -62, 0, 62, 124][:n]
    r.shuffle(offs)
    return [540 + o + r.uniform(-8, 8) for o in offs]

def sim_round(spec, seed, t0, record=False):
    r = random.Random(seed); n = len(spec['balls'])
    br = spec.get('ball_r', 22); g = spec.get('gravity', 1300); rest = spec.get('restitution', 0.5)
    xs = start_xs(r, n)
    order = r.sample(range(n), n)  # release order
    balls = [dict(p=np.array([xs[i], START_Y]), v=np.array([r.uniform(-30, 30), 0.0]), go=0.12 * order[i], land=None, bin=None, slot=None)
             for i in range(n)]
    events = []; frames = []; t = 0.0; lastf = -1; stacks = [0] * NB
    while t < 12:
        for i, b in enumerate(balls):
            if b['land'] is not None or t < b['go']: continue
            b['v'][1] += g * DT; b['p'] = b['p'] + b['v'] * DT
            for k, (px, py) in enumerate(PEGS):
                dx, dy = b['p'][0] - px, b['p'][1] - py; d = math.hypot(dx, dy)
                if 0 < d < br + PEG_R:
                    nrm = np.array([dx / d, dy / d]); vn = b['v'] @ nrm
                    if vn < 0:
                        b['v'] = b['v'] - (1 + rest) * vn * nrm
                        b['v'][0] += r.uniform(-60, 60)
                        if abs(b['v'][0]) < 120: b['v'][0] = (120 + r.uniform(0, 80)) * (1 if (dx > 0 if abs(dx) > 1 else r.random() < 0.5) else -1)
                        events.append((t0 + t, 'peg', i, k))
                    b['p'] = np.array([px, py]) + nrm * (br + PEG_R + 0.3)
            if b['p'][0] < X0 + br: b['p'][0] = X0 + br; b['v'][0] = abs(b['v'][0]) * 0.6
            if b['p'][0] > X1 - br: b['p'][0] = X1 - br; b['v'][0] = -abs(b['v'][0]) * 0.6
            sp = math.hypot(*b['v'])
            if sp > 1100: b['v'] = b['v'] / sp * 1100
            if b['p'][1] > BIN_TOP:
                bn = bin_of(b['p'][0]); b['land'] = t0 + t; b['bin'] = bn; b['slot'] = stacks[bn]; stacks[bn] += 1
                events.append((t0 + t, 'land', i, bn))
        live = [b for b in balls if b['land'] is None and t >= b['go']]
        for a_i in range(len(live)):
            for c_i in range(a_i + 1, len(live)):
                a, c = live[a_i], live[c_i]; dv = c['p'] - a['p']; dd = math.hypot(*dv)
                if 0 < dd < 2 * br:
                    nrm = dv / dd; rel = (a['v'] - c['v']) @ nrm
                    if rel > 0: a['v'] = a['v'] - rel * nrm; c['v'] = c['v'] + rel * nrm
                    ov = 2 * br - dd; a['p'] -= nrm * ov / 2; c['p'] += nrm * ov / 2
        gf = int(math.floor((t0 + t) * FPS + 1e-9))
        if record and gf != lastf:
            frames.append((gf, [(b['p'].copy(), b['land'], b['bin'], b['slot']) for b in balls])); lastf = gf
        if all(b['land'] is not None for b in balls): break
        t += DT
    return dict(events=events, end=t0 + t, frames=frames, bins=[b['bin'] for b in balls], lands=[b['land'] for b in balls])

def run_all(spec, seeds, record=False):
    t = LEAD; rounds = []
    for s in seeds:
        res = sim_round(spec, s, t, record); res['start'] = t; rounds.append(res); t = res['end'] + HOLD
    return rounds

def setup(ctx):
    spec = ctx.spec; vals = spec['bins']; n = len(spec['balls']); R = spec.get('rounds', 3)
    lo, hi = spec.get('round_window', [2.6, 4.6]); base = spec.get('seed', 1) * 10
    good = []; s = base
    while len(good) < 60 and s < base + 3000:
        res = sim_round(spec, s, 0.0)
        if lo <= res['end'] <= hi and len(set(res['bins'])) >= 3: good.append((s, res['bins']))
        s += 1
    chosen = None
    for strict in (True, False):
        for j in range(len(good) - R + 1):
            combo = good[j:j + R]; tot = [0] * n; leaders = []
            for (_, bins) in combo:
                for i in range(n): tot[i] += vals[bins[i]]
                leaders.append(max(range(n), key=lambda i: tot[i]))
            top = sorted(tot)
            if top[-1] <= top[-2]: continue
            if strict and spec.get('want_comeback') and leaders[-2] == leaders[-1]: continue
            if strict and spec.get('want_jackpot') and not any(vals[b] == max(vals) for (_, bins) in combo for b in bins): continue
            chosen = [c[0] for c in combo]; break
        if chosen: break
    chosen = chosen or [g[0] for g in good[:R]]
    ctx.seeds = chosen
    ctx.rounds = run_all(spec, chosen, record=True)
    ctx.end = ctx.rounds[-1]['end'] + 0.5
    ctx.total_override = ctx.end + spec.get('outro', 4.2)
    ctx.frame_map = {}
    for k, rd in enumerate(ctx.rounds):
        for fi, bl in rd['frames']: ctx.frame_map[fi] = (k, bl)
    ctx.score_ev = []  # (t, ball, value)
    tot = [0] * n
    for rd in ctx.rounds:
        for i in range(n):
            v = vals[rd['bins'][i]]; tot[i] += v; ctx.score_ev.append((rd['lands'][i], i, v))
    ctx.final = tot; ctx.winner = max(range(n), key=lambda i: tot[i])
    print('plinko seeds', chosen, 'round ends', [round(rd['end'], 2) for rd in ctx.rounds],
          'totals', {spec['balls'][i]['name']: tot[i] for i in range(n)}, 'winner', spec['balls'][ctx.winner]['name'],
          'total', round(ctx.total_override, 2))
    ctx.peg_hits = [(t, k) for rd in ctx.rounds for (t, kind, i, k) in rd['events'] if kind == 'peg']

def sfx(ctx):
    mel = MELODIES[ctx.spec.get('melody', 'canon')]; out = []; ni = 0; last = -1
    evs = sorted([e for rd in ctx.rounds for e in rd['events']])
    for rd in ctx.rounds: out.append((rd['start'], 'whoosh', 0.5))
    for (t, kind, i, k) in evs:
        if kind == 'peg':
            if t - last < 0.085: continue
            last = t; out.append((t, f"note:{mel[ni % len(mel)] + ctx.spec.get('transpose', 0)}", 0.5)); ni += 1
        elif kind == 'land':
            v = ctx.spec['bins'][k]
            out.append((t, 'pop', 1.0))
            if v == max(ctx.spec['bins']): out.append((t + 0.03, 'ding', 0.6))
    out.append((ctx.end + 0.05, 'reveal', 1.0))
    return out

def state_at(ctx, t):
    fi = int(round(t * FPS))
    if fi in ctx.frame_map: return ctx.frame_map[fi]
    # before first drop: balls waiting at the top; between drops: last frame of previous drop
    if t < ctx.rounds[0]['start']: return 0, None
    best = None
    for k, rd in enumerate(ctx.rounds):
        if rd['frames'] and rd['frames'][0][0] <= fi: best = (k, rd['frames'][-1][1] if fi > rd['frames'][-1][0] else None)
    return best if best else (0, None)

_base = {}
def draw(ctx, t):
    spec = ctx.spec; pal = ctx.pal; n = len(spec['balls']); vals = spec['bins']; br = spec.get('ball_r', 22)
    if id(ctx) not in _base: _base[id(ctx)] = gradient(pal['bg1'], pal['bg2'], angle=10)
    im = _base[id(ctx)].copy(); d = ImageDraw.Draw(im)
    gl = Image.new('RGB', (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    # board frame
    d.rounded_rectangle((X0 - 14, START_Y - 50, X1 + 14, BIN_FLOOR + 14), radius=30, outline=mix(pal['bg2'], pal['fg'], 0.35), width=5)
    # pegs (flash when hit)
    hot = {}
    for (th, k) in ctx.peg_hits:
        if 0 <= t - th < 0.3: hot[k] = max(hot.get(k, 0), 1 - (t - th) / 0.3)
    for k, (px, py) in enumerate(PEGS):
        h = hot.get(k, 0); rr = PEG_R + 5 * h
        c = mix(mix(pal['bg2'], pal['fg'], 0.75), pal['acc2'], h)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=c)
        if h > 0: gd.ellipse(((px - 22) / 4, (py - 22) / 4, (px + 22) / 4, (py + 22) / 4), fill=pal['acc2'])
    # bins + values
    top = max(vals)
    for b in range(NB + 1):
        x = X0 + b * (X1 - X0) / NB
        d.line((x, BIN_TOP - 10, x, BIN_FLOOR), fill=mix(pal['bg2'], pal['fg'], 0.6), width=6)
    d.line((X0, BIN_FLOOR, X1, BIN_FLOOR), fill=mix(pal['bg2'], pal['fg'], 0.6), width=6)
    for b, v in enumerate(vals):
        col = pal['acc2'] if v == top else (pal['acc'] if v >= sorted(set(vals))[-2] else pal['fg'])
        d.text((bin_cx(b), BIN_FLOOR + 48), str(v), font=font('anton', 58), fill=col, anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    # balls
    k, bl = state_at(ctx, t)
    if bl is None and t < ctx.rounds[0]['start']:
        r0 = random.Random(ctx.seeds[0]); xs = start_xs(r0, n)
        bl = [(np.array([xs[i], START_Y]), None, None, None) for i in range(n)]
    if bl is not None:
        fi = int(round(t * FPS))
        for i, (p, land, bn, slot) in enumerate(bl):
            col = tuple(spec['balls'][i]['color'])
            if land is not None:
                x, y = bin_cx(bn), BIN_FLOOR - br - 4 - slot * (2 * br + 2)
                if slot * (2 * br + 2) > (BIN_FLOOR - BIN_TOP - 2 * br):  # bin full: tuck to the side
                    x += (slot % 2 * 2 - 1) * 12
            else:
                x, y = p
                for back in range(1, 6):
                    st = ctx.frame_map.get(fi - back)
                    if not st or st[0] != k or st[1][i][1] is not None: break
                    q = st[1][i][0]; s = br * (1 - back / 7)
                    d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(pal['bg1'], col, 0.5 * (1 - back / 6)))
            d.ellipse((x - br, y - br, x + br, y + br), fill=col, outline=(255, 255, 255), width=3)
            gd.ellipse(((x - br * 1.6) / 4, (y - br * 1.6) / 4, (x + br * 1.6) / 4, (y + br * 1.6) / 4), fill=col)
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    im = ImageChops.add(im, gl.point(lambda v: int(v * 0.5))); d = ImageDraw.Draw(im)
    # floating "+N" at landing
    for (tl, i, v) in ctx.score_ev:
        if 0 <= t - tl < 0.9:
            rd = None
            for rr_ in ctx.rounds:
                if rr_['start'] <= tl <= rr_['end'] + 1e-6: rd = rr_
            bn = rd['bins'][i]; a = ease_back((t - tl) / 0.25)
            sp = text_sprite(f'+{v}', 'anton', 64 if v < top else 84, tuple(spec['balls'][i]['color']), 6, (0, 0, 0))
            scaled_paste(im, sp, bin_cx(bn), BIN_TOP - 50 - 90 * ease_out((t - tl) / 0.9), a)
    # header (on screen from frame 0)
    text_block(d, spec['hook'], 'anton', W / 2 + 30, 235, 720, 200, pal['fg'], start=112, stroke=6)
    if spec.get('hook_sub') and t < ctx.end:
        d.text((W / 2, 385), spec['hook_sub'], font=font('archivo', 48), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    R = len(ctx.rounds); cur = 0
    for j, rd in enumerate(ctx.rounds):
        if t >= rd['start']: cur = j
    done = sum(1 for rd in ctx.rounds if t >= rd['end'])
    bx0, bx1 = 140, W - 140; seg = (bx1 - bx0 - 14 * (R - 1)) / R
    for j in range(R):
        x = bx0 + j * (seg + 14)
        d.rounded_rectangle((x, 440, x + seg, 458), radius=9, fill=pal['acc2'] if j < done else (pal['fg'] if j == cur else mix(pal['bg1'], pal['fg'], 0.25)))
    if t < ctx.end:
        d.text((W / 2, 495), spec.get('round_label', 'DROP {k}/{n}').format(k=cur + 1, n=R), font=font('archivo', 40), fill=pal['fg'], anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    # scoreboard (running totals)
    tot = [0] * n
    for (tl, i, v) in ctx.score_ev:
        if t >= tl: tot[i] += v
    lead = max(tot); cw = (W - 80) / n
    for i in range(n):
        col = tuple(spec['balls'][i]['color']); x = 40 + cw * i + cw / 2; y = 1715
        if lead > 0 and tot[i] == lead:
            d.rounded_rectangle((x - 82, y - 60, x + 82, y + 96), radius=24, outline=pal['acc2'], width=5)
        d.ellipse((x - 32, y - 32, x + 32, y + 32), fill=col, outline=(255, 255, 255), width=3)
        bump = 0
        for (tl, j, v) in ctx.score_ev:
            if j == i and 0 <= t - tl < 0.3: bump = 1 - (t - tl) / 0.3
        sp = text_sprite(str(tot[i]), 'anton', 56, pal['fg'], 5, (0, 0, 0))
        scaled_paste(im, sp, x, y + 64, 1 + 0.35 * bump)
    # winner + CTA + bonus
    if t >= ctx.end:
        b = spec['balls'][ctx.winner]; a = ease_back((t - ctx.end) / 0.5); cy = 1000
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((70, cy - 190, W - 70, cy + 340), radius=40, fill=(0, 0, 0, int(165 * clamp01((t - ctx.end) / 0.3))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        sp = text_sprite(spec.get('win_text', '{name} WINS!').format(name=b['name'].upper(), pts=ctx.final[ctx.winner]), 'anton', 140, tuple(b['color']), 12, (0, 0, 0))
        scaled_paste(im, sp, W / 2, cy - 70, a)
        if t > ctx.end + 0.9:
            dd = ImageDraw.Draw(im)
            text_block(dd, spec.get('cta', 'Did your color win?'), 'archivo', W / 2, cy + 90, 900, 120, pal['fg'], start=58, stroke=5)
            if spec.get('bonus'):
                text_block(dd, spec['bonus'], 'archivo', W / 2, cy + 240, 900, 150, pal['acc2'], start=50, stroke=5)
    return im
