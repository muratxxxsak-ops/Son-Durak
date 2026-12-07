"""Counting puzzle: "How many squares / rectangles do you see?"
The answer is COMPUTED from the grid (never typed by hand), then revealed group by group:
every counted shape flashes on the grid while a big counter ticks up.
spec: hook, hook_say, hook_big, hook_grid[cols,rows],
      rounds[{label, cols, rows, kind: squares|rects, say, think, reveal_say}],
      outro, outro_say, outro_big, outro_grid[cols,rows], outro_kind
"""
import math
from PIL import ImageDraw
from engine import W, H, font, mix, clamp01, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, progress, card, ring_timer

CARD = (16, 14, 30)

def shapes(cols, rows, kind):
    """All axis-aligned sub-rectangles of a cols x rows grid, grouped by size (w,h)."""
    groups = {}
    for w in range(1, cols + 1):
        for h in range(1, rows + 1):
            if kind == 'squares' and w != h: continue
            key = (w, h) if kind == 'rects' else (w, w)
            for x in range(cols - w + 1):
                for y in range(rows - h + 1):
                    groups.setdefault(key, []).append((x, y, x + w, y + h))
    order = sorted(groups, key=lambda k: (k[0] * k[1], k))
    if kind == 'squares': order = sorted(groups)
    return [(k, groups[k]) for k in order]

def total(cols, rows, kind):
    return sum(len(v) for _, v in shapes(cols, rows, kind))

NUM = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
       'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty']
def word(n): return NUM[n] if n < len(NUM) else str(n)

def reveal_text(rd):
    """Auto spoken breakdown so the voice always matches the computed answer."""
    g = shapes(rd['cols'], rd['rows'], rd['kind']); parts = []
    for (w, h), lst in g:
        parts.append(f"{word(len(lst))} {w} by {h}")
    tot = sum(len(l) for _, l in g)
    return ', '.join(parts) + f". {word(tot).capitalize()}!" + (' ' + rd['reveal_say'] if rd.get('reveal_say') else '')

def build(spec):
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.2)]
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='ask', ri=i, say=rd['say'], min=1.4, pad=0.1))
        segs.append(dict(kind='think', ri=i, min=rd.get('think', 3.0), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=reveal_text(rd), min=3.0, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=3.0, pad=0.6))
    return segs

def setup(ctx):
    ctx.groups = [shapes(rd['cols'], rd['rows'], rd['kind']) for rd in ctx.spec['rounds']]
    ctx.answers = [sum(len(l) for _, l in g) for g in ctx.groups]

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.5))
        if s['kind'] == 'ask': out.append((s['start'], 'whoosh', 0.7))
        if s['kind'] == 'think':
            d = s['end'] - s['start']
            for k in range(int(d)): out.append((s['start'] + k, 'tick' if k % 2 == 0 else 'tock', 0.8))
        if s['kind'] == 'reveal':
            g = ctx.groups[s['ri']]; span = (s['end'] - s['start']) * 0.8; n = sum(len(l) for _, l in g)
            for j in range(n): out.append((s['start'] + span * j / n, 'pop', 0.35))
            out.append((s['start'] + span, 'ding', 0.9))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def grid_box(cols, rows, cy=900, maxw=760, maxh=680):
    cs = min(maxw / cols, maxh / rows)
    gw, gh = cs * cols, cs * rows
    return W / 2 - gw / 2, cy - gh / 2, cs

def draw_grid(d, cols, rows, x0, y0, cs, col, width=12):
    for c in range(cols + 1):
        d.line((x0 + c * cs, y0, x0 + c * cs, y0 + rows * cs), fill=col, width=width)
    for r in range(rows + 1):
        d.line((x0, y0 + r * cs, x0 + cols * cs, y0 + r * cs), fill=col, width=width)

def hl(d, rect, x0, y0, cs, col, width=16):
    a, b, c, e = rect; pad = 6
    d.rectangle((x0 + a * cs + pad, y0 + b * cs + pad, x0 + c * cs - pad, y0 + e * cs - pad), outline=col, width=width)

def big(im, text, y, size, col, a=1.0, maxw=980):
    scaled_paste(im, text_sprite(text, 'anton', size, col, 12, (0, 0, 0)), W / 2, y, a, maxw=maxw)

def teaser(ctx, im, lt, hook):
    spec = ctx.spec; pal = ctx.pal
    a = (0.88 + 0.12 * ease_back(lt / 0.45)) if hook else ease_back(lt / 0.45)
    big(im, spec['hook_big'] if hook else spec['outro_big'], 330, 150, pal['acc'], a)
    cols, rows = spec['hook_grid'] if hook else spec['outro_grid']
    card(im, (130, 520, W - 130, 1300), CARD, 46)
    d = ImageDraw.Draw(im)
    x0, y0, cs = grid_box(cols, rows, cy=910, maxw=640, maxh=640)
    draw_grid(d, cols, rows, x0, y0, cs, pal['fg'], 12)
    if not hook:  # outro: a question mark pulses over the grid (answer is for the comments)
        q = text_sprite('?', 'anton', 300, pal['acc2'], 14, (0, 0, 0)); scaled_paste(im, q, W / 2, 910, 0.9 + 0.1 * math.sin(lt * 6))
        d = ImageDraw.Draw(im)
    text_block(d, spec['hook'] if hook else spec['outro'], 'archivo', W / 2, 1490, 920, 260, pal['fg'], start=84, stroke=6, stroke_fill=(0, 0, 0))
    return im

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'blobs')); d = ImageDraw.Draw(im)
    if s['kind'] == 'hook': return teaser(ctx, im, lt, True)
    if s['kind'] == 'outro':
        im = teaser(ctx, im, lt, False); caption(ctx, im, t, cy=1700, size=70, fill=pal['fg'], hi=pal['acc']); return im
    ri = s['ri']; rd = spec['rounds'][ri]; n = len(spec['rounds'])
    progress(d, ctx, ri, n, y=150)
    d.text((W / 2, 250), rd['label'], font=font('anton', 84), fill=pal['acc'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    what = 'HOW MANY SQUARES?' if rd['kind'] == 'squares' else 'HOW MANY RECTANGLES?'
    d.text((W / 2, 350), what, font=font('archivo', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    if rd['kind'] == 'rects':
        d.text((W / 2, 425), '(squares count too)', font=font('inter_bold', 42), fill=pal['mut'], anchor='mm')
    card(im, (110, 500, W - 110, 1300), CARD, 46); d = ImageDraw.Draw(im)
    x0, y0, cs = grid_box(rd['cols'], rd['rows'], cy=900, maxw=720, maxh=680)
    sc = ease_back(lt / 0.4) if s['kind'] == 'ask' else 1.0
    if sc < 0.999:  # pop the grid in
        cx, cy = W / 2, 900; x0 = cx + (x0 - cx) * sc; y0 = cy + (y0 - cy) * sc; cs *= sc
    draw_grid(d, rd['cols'], rd['rows'], x0, y0, cs, pal['fg'], 12)
    if s['kind'] == 'ask':
        caption(ctx, im, t, cy=1520, size=80, fill=pal['fg'], hi=pal['acc'])
        return im
    if s['kind'] == 'think':
        dur = s['end'] - s['start']; left = max(0, math.ceil(dur - lt))
        ring_timer(d, W / 2, 1500, 110, 1 - lt / dur, pal['acc'], mix(pal['bg1'], (0, 0, 0), 0.4), 20, left, fill=pal['fg'])
        d.text((W / 2, 1700), 'COUNT FAST!', font=font('anton', 76), fill=pal['acc2'], anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        return im
    # reveal
    groups = ctx.groups[ri]; flat = [(k, r) for k, lst in groups for r in lst]; N = len(flat)
    span = (s['end'] - s['start']) * 0.8; j = min(N, int(lt / span * N) + 1) if lt < span else N
    if lt < span:
        k, rect = flat[j - 1]
        gi = [g[0] for g in groups].index(k)
        colr = pal['acc'] if gi % 2 == 0 else pal['acc2']
        hl(d, rect, x0, y0, cs, colr, 16)
        d.text((W / 2, 1360), f'{k[0]}×{k[1]}', font=font('archivo', 56), fill=colr, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    else:
        for gi, (k, lst) in enumerate(groups[-1:]):
            for r_ in lst: hl(d, r_, x0, y0, cs, pal['acc'], 16)
    pop = 1.0 + (0.25 * math.exp(-(lt - span) * 5) if lt >= span else 0)
    big(im, str(j), 1500, 210 if lt >= span else 170, pal['acc'] if lt >= span else pal['fg'], pop)
    caption(ctx, im, t, cy=1720, size=64, fill=pal['fg'], hi=pal['acc'])
    return im
