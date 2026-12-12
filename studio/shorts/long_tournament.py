"""Long-form video: COLOR BALL TOURNAMENT · Season N (1280x720, 30 fps). GROWTH.md §4 / LONGFORM.md.
Usage: python3 long_tournament.py specs/L001.json [--still] [--jobs 2]
16 colors -> 4 groups of 4 (Sumo Ring: last two on the shrinking ring go through)
         -> quarterfinals (Ring Escape: first ball OUT of the spinning ring advances)
         -> semifinals (Stay Inside: first ball to fall out of the ring is eliminated)
         -> final, best of 3 (sumo, escape, stay inside).
Every result comes from the physics simulation (formats/sumo.py, formats/lastball.py). Nothing is hand-picked.
Narration is generated after the simulations, so it always says what really happened.
"""
import sys, os, json, math, random, subprocess, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import engine
from engine import font, mix, clamp01, ease_back, ease_out, gradient, text_sprite, scaled_paste, SFX, music_bed, tts, SR, note_freq
import formats.sumo as SU, formats.lastball as LB
from formats.escape import MELODIES

W, H, FPS = 1280, 720, 30
AX, AY = 820, 380            # arena centre
SU.CX, SU.CY = AX, AY; LB.CX, LB.CY = AX, AY

# ------------------------------------------------------------------ simulations
def sumo_spec(n, R0=270):
    return dict(balls=[{}] * n, R0=R0, R_min=80, shrink=5.2, ball_r=22, dash=[190, 260], dash_gap=[0.8, 1.6], friction=2.0, bounce=1.0)

def ring_spec(n, mode):
    if mode == 'escape':
        return dict(balls=[{}] * n, R=250, ball_r=20, gravity=650, spin=0.9, gap0_deg=7, gap_grow=0.45)
    return dict(balls=[{}] * n, R=250, ball_r=20, gravity=0, spin=1.1, gap0_deg=5, gap_grow=0.75)

def pick(fn, ok, seed, tries=1500):
    for s in range(seed, seed + tries):
        r = fn(s)
        if ok(r): return s, r
    raise RuntimeError('no seed')

def run_sumo(n, seed, need_two=False):
    sp = sumo_spec(n)
    def ok(r):
        outs = [e[0] for e in r['events'] if e[1] == 'out']
        if len(outs) < (2 if need_two else 1) or outs[0] < 3: return False
        if not need_two and not r['end']: return False
        stop = outs[n - 3] if need_two else r['end']
        lo, hi = (24, 38) if need_two else (20, 36)
        return lo <= stop <= hi and all(b - a >= 1.2 for a, b in zip(outs, outs[1:]))
    s, _ = pick(lambda s: SU.simulate(sp, s, tmax=55), ok, seed)
    r = SU.simulate(sp, s, record=True, tmax=55); r['end'] = r['end'] or 55; outs = [e for e in r['events'] if e[1] == 'out']
    stop = outs[n - 3][0] if need_two else r['end']
    return dict(kind='sumo', spec=sp, seed=s, sim=r, stop=stop, order=r['order'], winner=r['winner'])

def run_ring(n, seed, mode):
    sp = ring_spec(n, mode)
    def ok(r):
        outs = [e[0] for e in r['events'] if e[1] == 'out']
        return bool(outs) and ((26 <= outs[0] <= 42) if mode == 'escape' else (22 <= outs[0] <= 38))
    s, _ = pick(lambda s: LB.simulate(sp, s, tmax=43), ok, seed)
    r = LB.simulate(sp, s, record=True, tmax=45)
    first = r['order'][0]; stop = [e[0] for e in r['events'] if e[1] == 'out'][0]
    other = 1 - first
    win = first if mode == 'escape' else other
    return dict(kind='ring', mode=mode, spec=sp, seed=s, sim=r, stop=stop, first=first, winner=win)

# ------------------------------------------------------------------ drawing
_cache = {}
def bgimg(pal):
    k = ('bg', pal)
    if k not in _cache:
        c1, c2 = PALS[pal]
        im = gradient(c1, c2, W, H, angle=25)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse((AX - 330, AY - 330, AX + 330, AY + 330), fill=(0, 0, 0, 150))
        ov = ov.filter(ImageFilter.GaussianBlur(28)); im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        d = ImageDraw.Draw(im); rr = random.Random(3)
        for _ in range(90):
            x, y, s = rr.uniform(0, W), rr.uniform(0, H), rr.uniform(0.8, 2.2)
            d.ellipse((x - s, y - s, x + s, y + s), fill=mix(c1, (255, 255, 255), 0.45))
        _cache[k] = im
    return _cache[k].copy()

PALS = {'groups': ((14, 10, 50), (70, 20, 120)), 'qf': ((5, 30, 60), (0, 110, 130)), 'sf': ((40, 6, 10), (130, 30, 20)),
        'final': ((10, 10, 14), (60, 50, 20)), 'intro': ((10, 6, 30), (40, 8, 70))}

def ball(d, gd, x, y, r, col, name=None, alpha=1.0):
    d.ellipse((x - r + 4, y - r + 8, x + r + 4, y + r + 8), fill=(0, 0, 0))
    d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(255, 255, 255), width=3)
    d.ellipse((x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.2), fill=mix(col, (255, 255, 255), 0.6))
    if gd is not None: gd.ellipse(((x - r * 1.5) / 4, (y - r * 1.5) / 4, (x + r * 1.5) / 4, (y + r * 1.5) / 4), fill=col)
    if name: d.text((x, y - r - 16), name, font=font('archivo', 18), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

def glow(im, gl, k=0.45):
    gl = gl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    return ImageChops.add(im, gl.point(lambda v: int(v * k)))

def draw_sumo(im, m, fi, cols, names, t_after_stop):
    sp = m['spec']; fr = m['sim']['frames'][fi]; R = fr['R']; br = sp['ball_r']
    d = ImageDraw.Draw(im); gl = Image.new('RGB', (W // 4, H // 4)); gd = ImageDraw.Draw(gl)
    plat = (70, 52, 150)
    d.ellipse((AX - R, AY - R + 16, AX + R, AY + R + 16), fill=mix(plat, (0, 0, 0), 0.55))
    d.ellipse((AX - R, AY - R, AX + R, AY + R), fill=plat)
    for k in (0.33, 0.66): d.ellipse((AX - R * k, AY - R * k, AX + R * k, AY + R * k), outline=mix(plat, (255, 255, 255), 0.22), width=3)
    rot = fi / FPS * 30
    for k in range(24):
        a0 = rot + k * 15
        d.arc((AX - R, AY - R, AX + R, AY + R), a0, a0 + 7.5, fill=(255, 214, 10), width=9)
        d.arc((AX - R, AY - R, AX + R, AY + R), a0 + 7.5, a0 + 15, fill=(20, 20, 24), width=9)
    t = fr['t']
    for i, (p, out) in sorted(enumerate(fr['balls']), key=lambda e: 0 if e[1][1] is not None else 1):
        col = cols[i]
        if out is not None:
            k = clamp01((t - out) / 0.9)
            if k < 1: s = br * (1 - 0.85 * k); d.ellipse((p[0] - s, p[1] - s, p[0] + s, p[1] + s), fill=mix(col, (0, 0, 0), k * 0.8))
            continue
        for back in range(1, 6):
            j = fi - back
            if j < 0: break
            q = m['sim']['frames'][j]['balls'][i][0]; s = br * (1 - back / 7)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix(plat, col, 0.45 * (1 - back / 6)))
        ball(d, gd, p[0], p[1], br, col, names[i])
    return glow(im, gl)

def draw_ring(im, m, fi, cols, names):
    sp = m['spec']; fr = m['sim']['frames'][fi]; R = sp['R']; br = sp['ball_r']
    d = ImageDraw.Draw(im); gl = Image.new('RGB', (W // 4, H // 4)); gd = ImageDraw.Draw(gl)
    gw = math.degrees(fr['gap']); rot = math.degrees(fr['rot']); a0 = rot + gw / 2; a1 = rot - gw / 2 + 360
    rc = (0, 245, 212) if m['mode'] == 'escape' else (255, 90, 60)
    d.arc((AX - R - 10, AY - R - 10, AX + R + 10, AY + R + 10), a0, a1, fill=mix((0, 0, 0), rc, 0.45), width=3)
    d.arc((AX - R, AY - R, AX + R, AY + R), a0, a1, fill=rc, width=9)
    gd.arc(((AX - R) / 4, (AY - R) / 4, (AX + R) / 4, (AY + R) / 4), a0, a1, fill=rc, width=3)
    for ed in (a0, a1):
        ra = math.radians(ed)
        d.line((AX + math.cos(ra) * (R - 16), AY + math.sin(ra) * (R - 16), AX + math.cos(ra) * (R + 22), AY + math.sin(ra) * (R + 22)), fill=(255, 214, 10), width=6)
    t = fr['t']
    for i, (p, out) in enumerate(fr['balls']):
        col = cols[i]
        if out is not None and (t - out > 1.6 or p[1] > H + 40 or p[1] < -40 or p[0] < 420 or p[0] > W + 40): continue
        for back in range(1, 6):
            j = fi - back
            if j < 0: break
            q = m['sim']['frames'][j]['balls'][i][0]; s = br * (1 - back / 7)
            d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=mix((10, 10, 20), col, 0.5 * (1 - back / 6)))
        ball(d, gd, p[0], p[1], br, col, names[i])
    return glow(im, gl)

def header(d, stage, sub=None):
    d.rounded_rectangle((20, 18, 400, 64), radius=22, fill=(0, 0, 0))
    d.text((210, 41), 'COLOR BALL TOURNAMENT · S1', font=font('archivo', 20), fill=(255, 214, 10), anchor='mm')
    d.text((210, 108), stage, font=font('anton', 44), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    if sub: d.text((210, 152), sub, font=font('archivo', 15), fill=(200, 200, 230), anchor='mm')

def roster(d, names, cols, status):
    """status per ball: None (in play), 'OUT n', 'THROUGH', 'WINS'"""
    y0 = 200; step = 64 if len(names) > 2 else 90
    for i, (n, c) in enumerate(zip(names, cols)):
        y = y0 + i * step; st = status[i]
        dead = st is not None and st.startswith('OUT')
        d.rounded_rectangle((30, y - 26, 390, y + 26), radius=26, fill=(0, 0, 0) if not dead else (30, 30, 34))
        d.ellipse((42, y - 18, 78, y + 18), fill=mix(c, (60, 60, 60), 0.6) if dead else c, outline=(255, 255, 255), width=2)
        d.text((92, y), n.upper(), font=font('archivo', 24), fill=(130, 130, 140) if dead else (255, 255, 255), anchor='lm')
        if st:
            colr = (255, 90, 90) if dead else (60, 230, 120)
            d.text((378, y), st, font=font('archivo', 20), fill=colr, anchor='rm')

def subtitle(im, text):
    if not text: return
    d = ImageDraw.Draw(im); f = font('archivo', 24)
    lines = engine.wrap(text, f, 880, d)
    y = H - 30 - 34 * len(lines)
    for k, l in enumerate(lines):
        d.text((W / 2 + 150, y + 34 * k + 17), l, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))

def mascot(im, t):
    scaled_paste(im, engine.mascot(110, (t % 3.2) < 0.12), 70, H - 70 + 4 * math.sin(t * 2.4), 1.0, maxw=None)

def big(im, text, col, y, a, size=84):
    sp = text_sprite(text, 'anton', size, col, 8, (0, 0, 0)); scaled_paste(im, sp, AX, y, a, maxw=900)

# ------------------------------------------------------------------ segment frames
def frame(seg, t, B):
    k = seg['type']
    if k == 'title': return frame_title(seg, t, B)
    if k == 'bracket': return frame_bracket(seg, t, B)
    if k == 'champion': return frame_champion(seg, t, B)
    return frame_match(seg, t, B)

def line_at(seg, t):
    for (t0, t1, txt) in seg.get('lines', []):
        if t0 - 0.1 <= t <= t1 + 0.4: return txt
    return None

def frame_match(seg, t, B):
    m = seg['m']; idx = seg['idx']; names = [B['names'][i] for i in idx]; cols = [B['cols'][i] for i in idx]
    im = bgimg(seg['pal']); t0 = seg['sim_start']; ts = t - t0
    nfr = len(m['sim']['frames']); stopfi = min(nfr - 1, int((m['stop'] + 1.2) * FPS))
    fi = 0 if ts < 0 else min(stopfi, int(ts * FPS))
    if m['kind'] == 'sumo': im = draw_sumo(im, m, fi, cols, names, ts - m['stop'])
    else: im = draw_ring(im, m, fi, cols, names)
    d = ImageDraw.Draw(im)
    header(d, seg['stage'], seg['rule'])
    # status from simulation time
    simt = max(0.0, ts); status = [None] * len(idx)
    if m['kind'] == 'sumo':
        n = len(idx)
        for place, (et, kind, i) in enumerate([e for e in m['sim']['events'] if e[1] == 'out']):
            if et <= simt and et <= m['stop'] + 1e-6: status[i] = 'OUT'
        if ts >= m['stop']:
            for i in range(n):
                if status[i] is None: status[i] = 'WINS' if seg.get('single') else ('THROUGH')
    else:
        if ts >= m['stop']:
            for i in range(len(idx)): status[i] = 'WINS' if i == m['winner'] else 'OUT'
    roster(d, names, cols, status)
    # countdown before the simulation
    if -1.5 <= ts < 0:
        n = int(math.ceil(-ts / 0.5)); a = ease_back(1 - ((-ts) % 0.5) / 0.5)
        big(im, str(n), (255, 214, 10), AY, a, 150)
    elif 0 <= ts < 0.6:
        big(im, 'GO!', (60, 230, 120), AY, ease_back(ts / 0.3), 130)
    if ts >= m['stop']:
        a = ease_back((ts - m['stop']) / 0.45)
        big(im, seg['result_big'], seg['result_col'], 70, a, 64)
    if seg.get('after_score') and ts >= m['stop'] + 0.6:
        ImageDraw.Draw(im).text((210, 400), seg['after_score'], font=font('archivo', 24), fill=(255, 214, 10), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_title(seg, t, B):
    im = bgimg('intro'); d = ImageDraw.Draw(im)
    n = len(B['names']); a = ease_out(t / 1.2)
    for i in range(n):
        ang = 2 * math.pi * i / n + t * 0.35; r = 250
        x = W / 2 + math.cos(ang) * r * 1.9; y = H / 2 + 40 + math.sin(ang) * r * 0.9
        ball(d, None, x, y, 26, B['cols'][i])
    sp = text_sprite('COLOR BALL TOURNAMENT', 'anton', 96, (255, 255, 255), 8, (0, 0, 0)); scaled_paste(im, sp, W / 2, H / 2 - 40, 0.6 + 0.4 * a, maxw=1100)
    sp = text_sprite('SEASON 1 · 16 COLORS · 1 CHAMPION', 'archivo', 40, (255, 214, 10), 5, (0, 0, 0)); scaled_paste(im, sp, W / 2, H / 2 + 50, a, maxw=1100)
    if t > 3: d.text((W / 2, H / 2 + 115), 'Pick your color and comment it NOW', font=font('archivo', 30), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_bracket(seg, t, B):
    im = bgimg('intro'); d = ImageDraw.Draw(im)
    d.text((W / 2, 50), seg['title'], font=font('anton', 54), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    cols_x = [140, 470, 810, 1120]
    # column 0: groups
    for g in range(4):
        y0 = 100 + g * 122
        d.rounded_rectangle((30, y0, 260, y0 + 112), radius=16, fill=(0, 0, 0))
        d.text((145, y0 + 16), f'GROUP {"ABCD"[g]}', font=font('archivo', 18), fill=(255, 214, 10), anchor='mm')
        for k, i in enumerate(B['groups'][g]):
            y = y0 + 40 + k * 22; q = B['state']['qual'].get(i) if seg['level'] >= 1 else None
            out = seg['level'] >= 1 and q is None
            d.ellipse((46, y - 8, 62, y + 8), fill=mix(B['cols'][i], (50, 50, 50), 0.7) if out else B['cols'][i])
            d.text((72, y), B['names'][i] + ('  · IN' if q else ''), font=font('archivo', 16), fill=(120, 120, 130) if out else (255, 255, 255), anchor='lm')
    def slot(x, y, i, dim=False):
        d.rounded_rectangle((x - 120, y - 20, x + 120, y + 20), radius=20, fill=(0, 0, 0) if i is not None else (30, 30, 40))
        if i is None: d.text((x, y), '?', font=font('archivo', 20), fill=(120, 120, 130), anchor='mm'); return
        c = B['cols'][i]; d.ellipse((x - 108, y - 12, x - 84, y + 12), fill=mix(c, (50, 50, 50), 0.7) if dim else c)
        d.text((x - 72, y), B['names'][i].upper(), font=font('archivo', 18), fill=(120, 120, 130) if dim else (255, 255, 255), anchor='lm')
    S = B['state']
    for q in range(4):
        pair = S['qf_pairs'][q] if seg['level'] >= 1 else (None, None)
        w = S['qf_win'][q] if seg['level'] >= 2 else None
        for k in range(2):
            y = 120 + q * 140 + k * 50; i = pair[k]
            slot(cols_x[1], y, i, dim=(w is not None and i != w))
    for s in range(2):
        pair = (S['qf_win'][2 * s], S['qf_win'][2 * s + 1]) if seg['level'] >= 2 else (None, None)
        w = S['sf_win'][s] if seg['level'] >= 3 else None
        for k in range(2):
            y = 190 + s * 280 + k * 70; i = pair[k]
            slot(cols_x[2], y, i, dim=(w is not None and i != w))
    pair = tuple(S['sf_win']) if seg['level'] >= 3 else (None, None)
    for k in range(2): slot(cols_x[3], 300 + k * 70, pair[k])
    d.text((cols_x[3], 250), 'FINAL', font=font('anton', 36), fill=(255, 214, 10), anchor='mm')
    for x, lab in zip(cols_x[1:3], ('QUARTERFINALS', 'SEMIFINALS')):
        d.text((x, 92), lab, font=font('archivo', 20), fill=(200, 200, 230), anchor='mm')
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_champion(seg, t, B):
    im = bgimg('final'); d = ImageDraw.Draw(im); c = B['champ']
    for k in range(40):
        rr = random.Random(k); x = rr.uniform(0, W); y = (rr.uniform(-H, 0) + t * rr.uniform(80, 200)) % H
        d.rectangle((x, y, x + 8, y + 14), fill=rr.choice([(255, 214, 10), (255, 90, 90), (60, 230, 120), (40, 220, 255), (255, 255, 255)]))
    a = ease_back(t / 0.6)
    gl = Image.new('RGB', (W // 4, H // 4)); gd = ImageDraw.Draw(gl)
    ball(d, gd, W / 2, 200, 80 * a + 1, B['cols'][c])
    im = glow(im, gl, 0.3)
    big2 = text_sprite(f"{B['names'][c].upper()} IS THE CHAMPION!", 'anton', 80, B['cols'][c], 8, (0, 0, 0)); scaled_paste(im, big2, W / 2, 360, a, maxw=1150)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 430), f"2nd: {B['names'][B['runner']]}   ·   3rd: {B['names'][B['third']]}", font=font('archivo', 26), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    if t > 6: d.text((W / 2, 480), 'Did your color win? Comment below · Subscribe for Season 2', font=font('archivo', 28), fill=(255, 214, 10), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

# ------------------------------------------------------------------ build plan
def build(spec):
    rnd = random.Random(spec['seed'])
    names = [b['name'] for b in spec['balls']]; cols = [tuple(b['color']) for b in spec['balls']]
    order = list(range(16)); rnd.shuffle(order)
    groups = [order[g * 4:(g + 1) * 4] for g in range(4)]
    B = dict(names=names, cols=cols, groups=groups, state=dict(qual={}, qf_pairs=[], qf_win=[], sf_win=[]))
    segs = []; seed = spec['seed'] * 10
    N = lambda i: names[i]
    def andlist(xs): return ', '.join(xs[:-1]) + ' and ' + xs[-1]
    segs.append(dict(type='title', voice=[spec['intro_say']], min=9))
    segs.append(dict(type='bracket', level=0, title='THE DRAW', voice=[spec['draw_say'].format(
        A=andlist([N(i) for i in groups[0]]), B=andlist([N(i) for i in groups[1]]), C=andlist([N(i) for i in groups[2]]), D=andlist([N(i) for i in groups[3]]))], min=8))
    gw, g2 = [], []
    for g in range(4):
        idx = groups[g]; m = run_sumo(4, seed + g * 97, need_two=True)
        outs = [e[2] for e in m['sim']['events'] if e[1] == 'out'][:2]
        surv = [k for k in range(4) if k not in outs]
        gw.append(idx[surv[0]]); g2.append(idx[surv[1]])
        for k in surv: B['state']['qual'][idx[k]] = "ABCD"[g]
        intro = spec['group_say'][g].format(L="ABCD"[g], P=andlist([N(i) for i in idx]))
        res = f"{N(idx[surv[0]])} and {N(idx[surv[1]])} survive and go through! {N(idx[outs[0]])} and {N(idx[outs[1]])} are out."
        segs.append(dict(type='match', m=m, idx=idx, pal='groups', stage=f'GROUP {"ABCD"[g]}', rule='Sumo Ring · last 2 on the ring go through',
                         voice=[intro], result=[res], result_big='TWO GO THROUGH!', result_col=(60, 230, 120)))
        if g == 1: segs[-1]['result'].append(spec['mid_cta'])
    B['state']['qf_pairs'] = [(gw[0], g2[1]), (gw[1], g2[0]), (gw[2], g2[3]), (gw[3], g2[2])]
    segs.append(dict(type='bracket', level=1, title='QUARTERFINALS', voice=[spec['qf_say'].format(
        P='; '.join(f"{N(a)} against {N(b)}" for a, b in B['state']['qf_pairs']))], min=8))
    for q, (a, b) in enumerate(B['state']['qf_pairs']):
        m = run_ring(2, seed + 1000 + q * 53, 'escape'); idx = [a, b]; w = idx[m['winner']]; B['state']['qf_win'].append(w)
        segs.append(dict(type='match', m=m, idx=idx, pal='qf', stage=f'QUARTERFINAL {q + 1}', rule='Ring Escape · first ball OUT advances', single=True,
                         voice=[f"Quarterfinal {q + 1}. {N(a)} against {N(b)}. The first ball to escape the spinning ring goes through."],
                         result=[f"{N(w)} escapes first! {N(w)} is in the semifinals."], result_big=f'{N(w).upper()} ESCAPES!', result_col=B['cols'][w]))
    segs.append(dict(type='bracket', level=2, title='SEMIFINALS', voice=[spec['sf_say'].format(
        A=N(B['state']['qf_win'][0]), B=N(B['state']['qf_win'][1]), C=N(B['state']['qf_win'][2]), D=N(B['state']['qf_win'][3]))], min=8))
    sf_lose = []
    for s in range(2):
        a, b = B['state']['qf_win'][2 * s], B['state']['qf_win'][2 * s + 1]
        m = run_ring(2, seed + 2000 + s * 71, 'inside'); idx = [a, b]; w = idx[m['winner']]; l = idx[1 - m['winner']]
        B['state']['sf_win'].append(w); sf_lose.append(l)
        segs.append(dict(type='match', m=m, idx=idx, pal='sf', stage=f'SEMIFINAL {s + 1}', rule='Stay Inside · first ball OUT is eliminated', single=True,
                         voice=[f"Semifinal {s + 1}. {N(a)} against {N(b)}. No gravity this time, and the gap keeps growing. Whoever slips out first is eliminated."],
                         result=[f"{N(l)} slips out! {N(w)} is going to the final!"], result_big=f'{N(w).upper()} TO THE FINAL!', result_col=B['cols'][w]))
    m = run_sumo(2, seed + 2500); idx = sf_lose[:]; w3 = idx[m['winner']]
    segs.append(dict(type='match', m=m, idx=idx, pal='sf', stage='3RD PLACE', rule='Sumo Ring · last ball on the ring takes bronze', single=True,
                     voice=[f"Before the final, the match for third place. {N(idx[0])} against {N(idx[1])} on the sumo ring."],
                     result=[f"{N(w3)} takes the bronze!"], result_big=f'{N(w3).upper()} TAKES BRONZE', result_col=B['cols'][w3]))
    B['third'] = w3
    a, b = B['state']['sf_win']; idx = [a, b]
    segs.append(dict(type='bracket', level=3, title='THE FINAL', voice=[spec['final_say'].format(A=N(a), B=N(b))], min=8))
    wins = [0, 0]; rounds = [('sumo', 'Sumo Ring · last ball on the ring wins'), ('escape', 'Ring Escape · first ball OUT wins'), ('inside', 'Stay Inside · first ball OUT loses')]
    for r_i, (kind, rule) in enumerate(rounds):
        if max(wins) == 2: break
        m = run_sumo(2, seed + 3000 + r_i * 31) if kind == 'sumo' else run_ring(2, seed + 3000 + r_i * 31, kind)
        w = m['winner']; wins[w] += 1
        sc = f"{N(a)} {wins[0]} – {wins[1]} {N(b)}"
        intro = [f"Final, round {r_i + 1}. " + {'sumo': 'The sumo ring. Push your rival off the edge.', 'escape': 'Ring escape. First one out wins the round.',
                                                 'inside': 'Stay inside. First one out loses the round.'}[kind]]
        res = [f"{N(idx[w])} takes round {r_i + 1}! It's {wins[w]} to {wins[1 - w]}."] if max(wins) < 2 else [f"{N(idx[w])} wins the final!"]
        segs.append(dict(type='match', m=m, idx=idx, pal='final', stage=f'FINAL · ROUND {r_i + 1}', rule=rule + ' · best of 3', single=True, score=None,
                         voice=intro, result=res, result_big=f'{N(idx[w]).upper()} TAKES ROUND {r_i + 1}', result_col=B['cols'][idx[w]], after_score=sc))
    champ = idx[0] if wins[0] == 2 else idx[1]; runner = idx[1] if champ == idx[0] else idx[0]
    B.update(champ=champ, runner=runner, sf_lose=sf_lose)
    segs.append(dict(type='champion', voice=[spec['champ_say'].format(C=N(champ), R=N(runner))], min=12))
    return B, segs

def timeline(spec, B, segs):
    voice = spec['voice']; rate = spec.get('rate', '+0%')
    for s in segs:
        clips = []; lines = []; t = 0.6
        for txt in s['voice']:
            y, _ = tts(txt, voice, rate); clips.append((t, y)); lines.append((t, t + len(y) / SR, txt)); t += len(y) / SR + 0.35
        if s['type'] == 'match':
            s['sim_start'] = t + 1.5; m = s['m']; stop = m['stop']
            t = s['sim_start'] + stop + 0.4
            for txt in s['result']:
                y, _ = tts(txt, voice, rate); clips.append((t, y)); lines.append((t, t + len(y) / SR, txt)); t += len(y) / SR + 0.35
            s['dur'] = max(t + 1.2, s['sim_start'] + stop + 3.5)
        else:
            s['dur'] = max(t + 0.8, s.get('min', 6))
        s['clips'] = clips; s['lines'] = lines
    return sum(s['dur'] for s in segs)

def seg_audio(spec, s, si):
    n = int(s['dur'] * SR) + SR // 10; v = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    for off, y in s['clips']:
        a = int(off * SR); v[a:a + len(y)] += y[:n - a]
    ev = []
    if s['type'] == 'match':
        m = s['m']; t0 = s['sim_start']; mel = MELODIES[['ode', 'elise', 'canon', 'twinkle', 'mountain'][si % 5]]; ni = 0; last = -1
        for k in range(3): ev.append((t0 - 1.5 + 0.5 * k, 'tick', 0.6))
        ev.append((t0, 'ding', 0.6))
        for (et, kind, i) in m['sim']['events']:
            if et > m['stop'] + 0.05: break
            if kind in ('hit', 'bounce') and et - last > 0.09:
                last = et; ev.append((t0 + et, f'note:{mel[ni % len(mel)] + 12}', 0.55)); ni += 1
            elif kind == 'out': ev.append((t0 + et, 'pop', 0.9)); ev.append((t0 + et, 'whoosh', 0.4))
        ev.append((t0 + m['stop'] + 0.05, 'reveal', 0.9)); ev.append((t0 + m['stop'] + 0.07, 'crunch', 0.7))
    elif s['type'] == 'champion':
        ev += [(0.2, 'reveal', 1.0), (0.25, 'crunch', 0.8), (1.0, 'ding', 0.6)]
    else:
        ev.append((0.1, 'whoosh', 0.5))
    for (tt, name, g) in ev:
        y = SFX(name) * g; a = int(tt * SR)
        if 0 <= a < n: fx[a:a + len(y)] += y[:n - a]
    mood = {'title': 'happy', 'bracket': 'pulse', 'champion': 'happy'}.get(s['type'], ['pulse', 'tension', 'chill', 'mystery'][si % 4])
    bed = music_bed(mood, n / SR, si + 3) * 0.55; bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    env = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
    master = v + fx + bed * (1 - 0.6 * np.clip(env / 0.05, 0, 1))
    master = np.tanh(master * 1.5) / 1.5; master = master[:int(s['dur'] * SR)]
    return master

_G = {}
def render_seg(args):
    si, outdir = args; spec, B, segs = _G['spec'], _G['B'], _G['segs']; s = segs[si]
    if s['type'] == 'match' and s.get('after_score'): pass
    wav = f'{outdir}/seg{si:02d}.wav'; mp4 = f'{outdir}/seg{si:02d}.mp4'
    pcm = (np.clip(seg_audio(spec, s, si), -1, 1) * 32767).astype(np.int16)
    with wave.open(wav, 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(pcm.tobytes())
    nf = int(round(s['dur'] * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-t', f'{nf / FPS:.3f}', mp4], stdin=subprocess.PIPE)
    for f_ in range(nf):
        im = frame(s, f_ / FPS, B)
        tt = f_ / FPS
        if s['type'] in ('title', 'bracket', 'pairs', 'groups') and 2.0 <= tt < 7.0:   # subscribe invite (12 Dec, user request)
            from formats.common import sub_card
            k = ease_back((tt - 2.0) / 0.35) if tt < 6.6 else clamp01((7.0 - tt) / 0.4)
            scaled_paste(im, sub_card('SUBSCRIBE', 'New ball races every week', 400, 80), W - 225, 60, k, maxw=None)
        a = clamp01(min(f_ / 6, (nf - 1 - f_) / 6))
        if a < 1: im = Image.blend(Image.new('RGB', (W, H)), im, a)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); return mp4

def main():
    a = sys.argv[1:]; spec = json.load(open(a[0])); still = '--still' in a
    jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    B, segs = build(spec); total = timeline(spec, B, segs)
    print(f"{spec['id']} segments={len(segs)} total={total / 60:.1f} min champion={B['names'][B['champ']]}")
    _G.update(spec=spec, B=B, segs=segs)
    if still:
        os.makedirs('/tmp/cs', exist_ok=True); picks = []
        for si, s in enumerate(segs):
            ts = [s['dur'] * 0.5] if s['type'] != 'match' else [s['sim_start'] - 1.0, s['sim_start'] + s['m']['stop'] * 0.5, s['sim_start'] + s['m']['stop'] + 1.0]
            picks += [frame(s, t, B) for t in ts]
        picks = picks[:30]; cols_n = 5; rows = math.ceil(len(picks) / cols_n)
        sheet = Image.new('RGB', (320 * cols_n, 180 * rows))
        for i, im in enumerate(picks): sheet.paste(im.resize((320, 180)), ((i % cols_n) * 320, (i // cols_n) * 180))
        sheet.save(f"/tmp/cs/{spec['id']}.jpg", quality=85); print('still -> /tmp/cs/' + spec['id'] + '.jpg'); return
    outdir = f"/tmp/long_{spec['id']}"; os.makedirs(outdir, exist_ok=True)
    with Pool(jobs) as pool: files = pool.map(render_seg, [(i, outdir) for i in range(len(segs))])
    lst = f'{outdir}/list.txt'; open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    dst = os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}.mp4"); os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', dst], check=True)
    # chapters + results for the description / state
    t = 0.0; chapters = []
    for s in segs:
        lab = {'title': 'Pick your color', 'champion': 'The champion'}.get(s['type']) or (s.get('title', '').title() if s['type'] == 'bracket' else s['stage'].title())
        chapters.append((t, lab)); t += round(s['dur'] * FPS) / FPS
    res = dict(champion=B['names'][B['champ']], runner_up=B['names'][B['runner']], semifinalists=[B['names'][i] for i in B['sf_lose']], third=B['names'][B['third']],
               groups={"ABCD"[g]: [B['names'][i] for i in B['groups'][g]] for g in range(4)},
               qualified={B['names'][i]: q for i, q in B['state']['qual'].items()},
               chapters=[f"{int(c // 60):02d}:{int(c % 60):02d} {l}" for c, l in chapters], duration_s=round(t, 1))
    json.dump(res, open(f"{outdir}/result.json", 'w'), indent=2); print(json.dumps(res, indent=2))
    # thumbnail
    th = frame_title(dict(segs[0], lines=[]), 4.0, B); d = ImageDraw.Draw(th)
    th.save(os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}_thumb.png"))
    print('done', dst, os.path.getsize(dst) / 1e6, 'MB')

if __name__ == '__main__':
    main()
