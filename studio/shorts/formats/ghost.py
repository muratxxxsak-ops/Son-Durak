"""Ghost numbers (22 Dec 2026, new eye/attention format): "Pause the video and the number disappears".
The whole board is random black/white-ish grain. The number is made of the SAME grain; only its grain moves.
Every single frame is therefore plain random noise (cells, mask and movement are all locked to one cell grid), so a
paused video or a screenshot shows nothing, while the moving video shows the number clearly (form from motion).
Levels get harder: more digits, moving background, more "snow" (cells redrawn at random on every step).
Reveal: the number's cells light up in color (ding + crunch). Digits come from the seed; no digit repeats in a number.
spec (levels_mode only): hook_big, hook_say, rounds[{label, task, say, digits, move[dx,dy], bg[dx,dy], snow, time}],
      grain{dark,light,hot_dark,hot_light}, bonus_text, seed. `{sum}` style answers: see answers()."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, FPS, font, mix, clamp01, ease_back, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, level_headline, level_pop, strip_on

N, CELL = 96, 10
BX, BY = 60, 420
STEP = 2                 # frames per grain step

def answers(spec):
    r = random.Random(spec.get('seed', 1)); out = []
    for rd in spec['rounds']:
        if rd.get('count'): out.append(int(rd['count'])); continue
        if rd.get('letter'): out.append(rd['letter']); continue
        if rd.get('shape'): out.append(rd['shape']); continue
        while True:
            ds = r.sample('123456789', int(rd['digits'])); v = int(''.join(ds))
            if v not in out: break
        out.append(v)
    return out

def build(spec):
    A = answers(spec); segs = []; n = len(A)
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 3.0)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=f"{A[i]} ghosts!" if rd.get('count') else ' '.join([f'{said(A[i])}!', rd.get('fact_say', '')]).strip(), delay=0.05, min=2.0 if i == n - 1 else 1.15, pad=0.15))
    return segs

def is_letter(v):
    return isinstance(v, str) and len(v) == 1

def letter_tiles(ctx, d, ri, revealed, t, lt):
    """28 Dec variant (rounds with 'letter'): found letters collect in a row; together they unscramble into a secret word."""
    n = len(ctx.ans); w, gap = 96, 18; x = W / 2 - (n * w + (n - 1) * gap) / 2; y = 1594
    for k in range(n):
        on = k < ri or (k == ri and revealed); now = k == ri
        g = 8 * math.exp(-lt * 7) if now and revealed else 0
        d.rounded_rectangle((x - g, y - g, x + w + g, y + w + g), radius=18, fill=(255, 255, 255) if on else (40, 24, 60), outline=(255, 214, 10) if now else (255, 255, 255), width=6)
        d.text((x + w / 2, y + w / 2), ctx.ans[k] if on else '?', font=font('archivo', 62), fill=(30, 20, 50) if on else (170, 150, 200), anchor='mm')
        x += w + gap

def said(v):
    """'cat' -> 'A cat', 'elephant' -> 'An elephant', numbers stay as they are"""
    if is_letter(v): return 'The letter ' + v
    return str(v) if not isinstance(v, str) else ('An ' if v[0] in 'aeiou' else 'A ') + v

def shape_mask(kind):
    """25 Dec variant: animal silhouettes (drawn here on a 960 px board) instead of numbers."""
    im = Image.new('L', (960, 960), 0); d = ImageDraw.Draw(im)
    el = lambda x, y, rx, ry, f=255: d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=f)
    pg = lambda *p: d.polygon(p, fill=255)
    if kind == 'fish':
        el(420, 480, 310, 200); pg((640, 480), (880, 270), (880, 690)); pg((330, 330), (520, 180), (560, 340)); el(250, 430, 38, 38, 0)
    elif kind == 'rabbit':
        el(480, 620, 235, 225); el(370, 270, 78, 215); el(590, 270, 78, 215); el(395, 580, 36, 36, 0); el(565, 580, 36, 36, 0)
    elif kind == 'butterfly':
        for s in (-1, 1): el(480 + s * 205, 340, 190, 185); el(480 + s * 165, 640, 145, 150); d.line((480, 250, 480 + s * 90, 110), fill=255, width=34)
        d.rectangle((452, 220, 508, 800), fill=255); el(480, 220, 48, 48)
    elif kind == 'cat':
        pg((230, 440), (250, 130), (460, 300)); pg((730, 440), (710, 130), (500, 300)); el(480, 520, 290, 260)
        el(370, 470, 44, 54, 0); el(590, 470, 44, 54, 0); pg_ = [(435, 590), (525, 590), (480, 650)]; d.polygon(pg_, fill=0)
    elif kind == 'elephant':
        el(570, 440, 290, 210); el(270, 380, 165, 165); d.rectangle((390, 520, 500, 830), fill=255); d.rectangle((690, 520, 800, 830), fill=255)
        d.line((170, 420, 130, 600, 150, 760, 230, 800), fill=255, width=88, joint='curve'); el(230, 800, 44, 44); d.line((840, 420, 905, 600), fill=255, width=34); el(230, 330, 28, 28, 0)
    elif kind == 'whale':                # 1 Jan 2027: sea animals
        el(400, 560, 330, 215); d.pieslice((70, 250, 730, 870), 20, 160, fill=255); pg((600, 480), (830, 330), (850, 400), (700, 690))
        pg((800, 400), (700, 210), (850, 270), (930, 170), (930, 330), (860, 420)); el(230, 540, 32, 32, 0); d.line((90, 640, 250, 680, 400, 660), fill=0, width=22)
        d.line((350, 360, 350, 250), fill=255, width=34); d.arc((210, 150, 350, 330), 180, 360, fill=255, width=34); d.arc((350, 150, 490, 330), 180, 360, fill=255, width=34)
    elif kind == 'starfish':
        pg(*[(480 + r * math.sin(math.pi * k / 5), 500 - r * math.cos(math.pi * k / 5)) for k in range(10) for r in ((400, 185)[k % 2],)])
        for k in range(5): a = 2 * math.pi * k / 5; el(480 + 385 * math.sin(a), 500 - 385 * math.cos(a), 46, 46)
        el(430, 470, 26, 34, 0); el(530, 470, 26, 34, 0); d.arc((420, 490, 540, 590), 20, 160, fill=0, width=22)
    elif kind == 'jellyfish':
        d.pieslice((170, 90, 790, 790), 180, 360, fill=255)
        for k in range(5): el(232 + 124 * k, 445, 62, 52)
        for k in range(5):
            x = 250 + 115 * k; d.line([(x + 34 * math.sin(j * .9 + k), 440 + j * 42) for j in range(11 if k % 2 == 0 else 9)], fill=255, width=42, joint='curve')
        el(390, 320, 34, 44, 0); el(570, 320, 34, 44, 0)
    elif kind == 'seahorse':
        d.line([(400, 250), (470, 200), (560, 240), (590, 340), (550, 430)], fill=255, width=120, joint='curve'); el(490, 220, 100, 92); pg((420, 190), (210, 260), (210, 320), (440, 290)); el(222, 290, 34, 44)
        pg((470, 150), (500, 50), (540, 120), (600, 80), (600, 180), (660, 190), (620, 260)); el(520, 510, 130, 170); pg((610, 420), (770, 400), (740, 500), (770, 590), (610, 590))
        pts = [(540, 620), (555, 710), (520, 790), (430, 830), (350, 790), (340, 715), (400, 680), (440, 720)]
        for k in range(len(pts) - 1):
            (xa, ya), (xb, yb) = pts[k], pts[k + 1]
            for j in range(9): r = 62 - 5.2 * (k + j / 8); el(xa + (xb - xa) * j / 8, ya + (yb - ya) * j / 8, r, r)
        el(470, 210, 27, 27, 0)
    elif kind == 'sea turtle':
        pg((330, 380), (110, 190), (60, 330), (270, 520)); pg((630, 380), (850, 190), (900, 330), (690, 520)); pg((340, 690), (200, 860), (310, 880), (440, 780)); pg((620, 690), (760, 860), (650, 880), (520, 780))
        el(480, 200, 92, 112); pg((450, 800), (510, 800), (480, 900)); el(480, 540, 245, 300)
        d.line([(480 + 120 * math.sin(math.pi * k / 3), 540 - 135 * math.cos(math.pi * k / 3)) for k in range(7)], fill=0, width=24, joint='curve')
        for k in range(6): a = math.pi * k / 3; d.line((480 + 120 * math.sin(a), 540 - 135 * math.cos(a), 480 + 225 * math.sin(a), 540 - 275 * math.cos(a)), fill=0, width=24)
    else: raise ValueError(kind)
    return np.asarray(im.resize((N, N), Image.BOX)) > 127

GW, GH = 21, 24          # size of one little ghost in cells
def ghost_mask():
    """30 Dec variant (rounds with 'count'): how many little ghosts hide in the grain? One ghost, drawn here."""
    k = 20; im = Image.new('L', (GW * k, GH * k), 0); d = ImageDraw.Draw(im); w, h = GW * k, GH * k
    d.pieslice((0, 0, w - 1, w - 1), 180, 360, fill=255); d.rectangle((0, w // 2, w, h - 4 * k), fill=255)
    for j in range(3): d.ellipse((j * w / 3, h - 8 * k, (j + 1) * w / 3, h - 1), fill=255)
    for x in (.32, .68): d.ellipse((w * x - 45, 7 * k, w * x + 45, 12 * k), fill=0)
    return np.asarray(im.resize((GW, GH), Image.BOX)) > 127

def ghost_spots(spec, ri):
    """(x, y, dx, dy, phase) per ghost: one slot of a 3 x 3 board each, so ghosts never touch."""
    rd = spec['rounds'][ri]; r = random.Random(spec.get('seed', 1) * 31 + ri); out = []; f = int(rd.get('float', 0))
    for sl in sorted(r.sample(range(9), int(rd['count']))):
        mx, my = r.choice(rd['moves']); x0, y0 = (sl % 3) * 32, (sl // 3) * 32
        out.append((x0 + r.randint(1 + f, 32 - GW - 1 - f), y0 + r.randint(1 + f, 32 - GH - 1 - f), mx, my, r.uniform(0, 6.28)))
    return out

def ghosts_at(ctx, ri, k):
    f = int(ctx.spec['rounds'][ri].get('float', 0))
    return [(x + int(round(f * math.sin(k * .11 + ph))), y + int(round(f * math.cos(k * .09 + ph))), mx, my) for x, y, mx, my, ph in ctx.spots[ri]]

def digit_mask(v):
    """boolean N x N mask of the number, drawn directly on the cell grid."""
    txt = str(v); s = 90
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    while True:
        bb = d0.textbbox((0, 0), txt, font=font('archivo', s))
        if bb[2] - bb[0] <= N - 12 and bb[3] - bb[1] <= N - 26: break
        s -= 1
    im = Image.new('L', (N, N), 0)
    ImageDraw.Draw(im).text(((N - bb[2] - bb[0]) / 2, (N - bb[3] - bb[1]) / 2), txt, font=font('archivo', s), fill=255)
    return np.asarray(im) > 127

def setup(ctx):
    ctx.spots = {i: ghost_spots(ctx.spec, i) for i, rd in enumerate(ctx.spec['rounds']) if rd.get('count')}; ctx.gm = ghost_mask()
    ctx.ans = answers(ctx.spec); ctx.masks = [shape_mask(v) if isinstance(v, str) and not is_letter(v) else digit_mask(v) for v in ctx.ans]; ctx.grains = []
    for i, rd in enumerate(ctx.spec['rounds']):
        r = np.random.RandomState(ctx.spec.get('seed', 1) * 7 + i)
        ctx.grains.append((r.rand(N, N) < 0.5, r.rand(N, N) < 0.5))
    print('ghost answers', ctx.ans, 'sum', sum(v for v in ctx.ans if not isinstance(v, str)))

def grain(ctx, ri, k):
    """boolean cell field of level ri at grain step k."""
    rd = ctx.spec['rounds'][ri]; B, D = ctx.grains[ri]
    mx, my = rd.get('move', [0, 1]); bx, by = rd.get('bg', [0, 0])
    if ri in ctx.spots:
        f = np.roll(B, (by * k, bx * k), (0, 1)).copy()
        for x, y, gx, gy in ghosts_at(ctx, ri, k):
            sl = (slice(y, y + GH), slice(x, x + GW)); f[sl] = np.where(ctx.gm, np.roll(D, (gy * k, gx * k), (0, 1))[sl], f[sl])
    else: f = np.where(ctx.masks[ri], np.roll(D, (my * k, mx * k), (0, 1)), np.roll(B, (by * k, bx * k), (0, 1)))
    sn = float(rd.get('snow', 0))
    if sn:
        r = np.random.RandomState(ctx.spec.get('seed', 1) * 1000 + ri * 5000 + k)
        f = np.where(r.rand(N, N) < sn, r.rand(N, N) < 0.5, f)
    return f

def sfx(ctx):
    out = [(0.0, 'boom', 0.6)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.6))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else:
            out.append((s['start'], 'ding', 0.9))
            if s['ri'] in ctx.spots: out += [(s['start'] + .09 * j, 'pop', 0.7) for j in range(1, len(ctx.spots[s['ri']]) + 1)]
    return out

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im)
    g = spec.get('grain', {}); dark = g.get('dark', [58, 48, 96]); light = g.get('light', [206, 200, 232])
    lv0 = next(x['start'] for x in ctx.tl if x.get('ri') == ri)
    k = int(round((t - lv0) * FPS)) // STEP; f = grain(ctx, ri, k)
    px = np.where(f[..., None], np.array(light, np.uint8), np.array(dark, np.uint8)).astype(np.uint8)
    if s['kind'] == 'reveal':
        a = clamp01(lt / 0.12); m = ctx.masks[ri]
        if ri in ctx.spots:
            m = np.zeros((N, N), bool)
            for x, y, _, _ in ghosts_at(ctx, ri, k): m[y:y + GH, x:x + GW] |= ctx.gm
        hot = np.where(f[..., None], np.array(g.get('hot_light', [255, 236, 90])), np.array(g.get('hot_dark', [255, 120, 30])))
        px = np.where(m[..., None], px * (1 - a) + hot * a, px * (1 - 0.55 * a)).astype(np.uint8)
    S = N * CELL
    d.rounded_rectangle((BX - 12, BY - 12, BX + S + 12, BY + S + 12), radius=20, fill=(255, 255, 255))
    im.paste(Image.fromarray(px).resize((S, S), Image.NEAREST), (BX, BY)); d = ImageDraw.Draw(im)
    if s['kind'] == 'reveal' and ri in ctx.spots:
        for j, (x, y, _, _) in enumerate(ghosts_at(ctx, ri, k)):
            if lt >= .09 * j: d.text((BX + (x + GW / 2) * CELL, BY + (y + GH * .72) * CELL), str(j + 1), font=font('anton', 92), fill=(255, 255, 255), anchor='mm', stroke_width=9, stroke_fill=(20, 12, 40))
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    def headline(text, size, sc):
        sp = text_sprite(text, 'anton', size, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, sc, maxw=780)
    cy = BY + S + 105
    if s['kind'] == 'timer':
        headline(level_headline(spec, ri, 'HOW MANY GHOSTS?' if ri in ctx.spots else 'WHAT LETTER?' if is_letter(ctx.ans[ri]) else 'WHAT ANIMAL?' if isinstance(ctx.ans[ri], str) else 'WHAT NUMBER?'), 96, level_pop(spec, lt)); d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt
        d.ellipse((W / 2 - 88, cy - 88, W / 2 + 88, cy + 88), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, W / 2, cy, 74, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 16, int(math.ceil(rem)), fill=(255, 255, 255))
        if not strip_on(ctx, t) and not is_letter(ctx.ans[ri]) and not (t < 5.1 and ri in ctx.spots and spec.get('prev_bonus')):
            d.text((W / 2, 1700), 'Pause = they disappear!' if ri in ctx.spots else 'Pause = it disappears!', font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else:
        headline(f"{ctx.ans[ri]} GHOSTS!" if ri in ctx.spots else f"IT'S '{ctx.ans[ri]}'!" if is_letter(ctx.ans[ri]) else f"IT'S {said(ctx.ans[ri]).upper()}!", 110, 1.0 + 0.18 * math.exp(-lt * 7))
        d = ImageDraw.Draw(im)
        if rd.get('fact'):        # 1 Jan 2027: fact reward, as in oddone
            d.rounded_rectangle((60, cy - 70, W - 60, cy + 70), radius=36, fill=(255, 255, 255), outline=pal['acc'], width=6); d.text((W / 2, cy - 36), spec.get('fact_label', 'TRUE FACT'), font=font('archivo', 30), fill=(200, 30, 60), anchor='mm')
            size = 62
            while d.textlength(rd['fact'], font=font('anton', size)) > W - 180: size -= 2
            d.text((W / 2, cy + 20), rd['fact'], font=font('anton', size), fill=(20, 20, 40), anchor='mm')
        else: d.text((W / 2, cy), 'DID YOU SEE THEM ALL?' if ri in ctx.spots else 'DID YOU SEE IT?', font=font('anton', 84), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    if is_letter(ctx.ans[ri]): letter_tiles(ctx, d, ri, s['kind'] == 'reveal', t, lt)
    return im
