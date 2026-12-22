"""Stroop reflex test: say the INK COLOR, not the word. Rounds get faster.
spec: hook, hook_say, hook_big, rounds[{label, say, n, interval, speed, reveal_say}], outro, outro_say, outro_big, colors(optional)
Words/inks are generated from the seed (ink never matches the word, no repeats back to back)."""
import math, random
from PIL import ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption, pill
from formats.common import bg, progress, card, shake, strip_on

INKS = {
    'RED': (255, 59, 59), 'BLUE': (60, 140, 255), 'GREEN': (40, 210, 90),
    'YELLOW': (255, 222, 40), 'PURPLE': (186, 92, 255), 'ORANGE': (255, 150, 30),
}
CARD = (18, 16, 28)

def build_levels(spec):
    """21 Dec rules (GROWTH §B): words flash from frame 0 with the voice on top, no intro/outro screens."""
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='play', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=rd['n'] * rd['interval'], pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd['reveal_say'], min=1.9 if i == n - 1 else 1.4, pad=0.1))
    return segs

def build(spec):
    if spec.get('levels_mode'): return build_levels(spec)
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.25)]
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='intro', ri=i, say=rd['say'], min=1.3, pad=0.15))
        segs.append(dict(kind='play', ri=i, min=rd['n'] * rd['interval'] + 0.2, pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd['reveal_say'], min=1.7, pad=0.2))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.6, pad=0.6))
    return segs

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); names = ctx.spec.get('colors', list(INKS))
    ctx.seq = []
    for rd in ctx.spec['rounds']:
        seq, pw, pi = [], None, None
        for _ in range(rd['n']):
            while True:
                w = r.choice(names); ink = r.choice(names)
                if ink != w and w != pw and ink != pi: break
            seq.append((w, ink)); pw, pi = w, ink
        ctx.seq.append(seq)

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.55))
        if s['kind'] == 'intro': out.append((s['start'], 'whoosh', 0.7))
        if s['kind'] == 'play':
            rd = ctx.spec['rounds'][s['ri']]
            for k in range(rd['n']): out.append((s['start'] + k * rd['interval'], 'tick' if k % 2 == 0 else 'tock', 0.85))
        if s['kind'] == 'reveal': out.append((s['start'], 'ding', 0.9))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def word_sprite(word, ink, size=210):
    return text_sprite(word, 'anton', size, ink, 10, (0, 0, 0))

def header(d, ctx, ri):
    pal = ctx.pal; rd = ctx.spec['rounds'][ri]; n = len(ctx.spec['rounds'])
    progress(d, ctx, ri, n, y=140)
    d.text((W / 2, 235), rd['label'], font=font('anton', 66 if ctx.spec.get('levels_mode') else 80), fill=pal['acc'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((W / 2, 335), 'SAY THE COLOR, NOT THE WORD', font=font('archivo', 50), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'rays')); d = ImageDraw.Draw(im)
    if s['kind'] in ('hook', 'outro'):
        hook = s['kind'] == 'hook'
        a = (0.85 + 0.15 * ease_back(lt / 0.45)) if hook else ease_back(lt / 0.45)
        big = spec.get('hook_big', 'SAY THE COLOR') if hook else spec.get('outro_big', 'LEVEL ?')
        sp = text_sprite(big, 'anton', 190, pal['acc'], 12, (0, 0, 0)); scaled_paste(im, sp, W / 2, 470, a, maxw=980)
        card(im, (150, 650, W - 150, 1010), CARD, 46)
        demo = spec.get('demo', ['BLUE', 'RED']) if hook else spec.get('outro_demo', ['GREEN', 'PURPLE'])
        sw = word_sprite(demo[0], INKS[demo[1]], 200); scaled_paste(im, sw, W / 2, 830, 1.0, maxw=680)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'] if hook else spec['outro'], 'archivo', W / 2, 1270, 920, 380, pal['fg'], start=88, stroke=6, stroke_fill=(0, 0, 0))
        if hook and lt > 0.9:
            d.text((W / 2, 1530), f'Answer: {demo[1]}', font=font('archivo', 64), fill=INKS[demo[1]], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        return im
    ri = s['ri']; rd = spec['rounds'][ri]; seq = ctx.seq[ri]
    header(d, ctx, ri)
    if s['kind'] == 'intro':
        a = ease_back(lt / 0.5)
        sp = text_sprite(rd.get('speed', ''), 'anton', 230, pal['fg'], 12, (0, 0, 0)); scaled_paste(im, sp, W / 2, 900, a)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1120), f"{rd['n']} words · {rd['interval']:.2g}s each", font=font('archivo', 58), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        caption(ctx, im, t, cy=1560, size=80, fill=pal['fg'], hi=pal['acc'])
        return im
    if s['kind'] == 'play':
        k = min(rd['n'] - 1, int(lt / rd['interval'])); kl = lt - k * rd['interval']
        ox, oy = shake(t, 4 if ri == len(spec['rounds']) - 1 else 0)
        card(im, (90, 560, W - 90, 1240), CARD, 50)
        w, ink = seq[k]
        pop = 0.86 + 0.14 * ease_back(kl / 0.18)
        scaled_paste(im, word_sprite(w, INKS[ink], 230), W / 2 + ox, 900 + oy, pop, maxw=820)
        d = ImageDraw.Draw(im)
        # dots: how far through the round
        n = rd['n']; gap = 54; x0 = W / 2 - gap * (n - 1) / 2
        for j in range(n):
            c = pal['acc'] if j < k else (pal['fg'] if j == k else mix(pal['bg1'], (0, 0, 0), 0.3))
            r_ = 16 if j == k else 11
            d.ellipse((x0 + j * gap - r_, 1340 - r_, x0 + j * gap + r_, 1340 + r_), fill=c)
        # speed bar
        frac = clamp01(lt / (n * rd['interval']))
        pill(d, (140, 1460, W - 140, 1500), fill=mix(pal['bg1'], (0, 0, 0), 0.45))
        pill(d, (140, 1460, 140 + (W - 280) * max(0.04, 1 - frac), 1500), fill=pal['acc'])
        if not strip_on(ctx, t): d.text((W / 2, 1590), 'SAY IT OUT LOUD!', font=font('anton', 70), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        return im
    # reveal: every word with its correct answer
    n = len(seq); cols = 3; rows = math.ceil(n / cols)
    gx0, gx1, gy0 = 90, W - 90, 470; cw = (gx1 - gx0) / cols; chh = min(260, 900 / rows)
    card(im, (gx0 - 10, gy0 - 20, gx1 + 10, gy0 + rows * chh + 20), CARD, 40)
    a = clamp01(lt / 0.6)
    for j, (w, ink) in enumerate(seq):
        if j / n > a + 0.05: continue
        cx = gx0 + (j % cols + 0.5) * cw; cy = gy0 + (j // cols) * chh + chh * 0.42
        scaled_paste(im, word_sprite(w, INKS[ink], 120), cx, cy, 1.0, maxw=cw - 30)
        ImageDraw.Draw(im).text((cx, cy + chh * 0.36), ink.lower(), font=font('inter_bold', 44), fill=(235, 235, 240), anchor='mm')
    if not strip_on(ctx, t): caption(ctx, im, t, cy=1650, size=80, fill=pal['fg'], hi=pal['acc'])
    return im
