"""Find-the-odd-one-out puzzle grids. spec: hook, hook_say, levels[{base, odd, cols, rows, say, label}], timer, found_say, outro, outro_say, grid_font
levels_mode (23 Dec 2026): rounds[{label, task, say, time, cols, rows, and either base/odd text or sprite: <formats/xmas.py or critters.py kind>}];
no intro/outro screens, countdown runs from second 0. The odd cell never repeats a screen zone two levels in a row."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, shake, level_headline, level_pop
from formats import xmas, critters, newyear, snacks, space, dinos

def sprite(rd, odd, size):
    """rounds[].sprite is a kind of formats/dinos.py, space.py, snacks.py, newyear.py, critters.py or xmas.py"""
    return next((m for m in (dinos, space, snacks, newyear, critters) if hasattr(m, rd['sprite'])), xmas).sprite(rd['sprite'], odd, size)

def build_levels(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 3.5)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd.get('found_say'), delay=0.1, min=2.2 if i == n - 1 else float(rd.get('reveal', 1.1)), pad=0.15))
    return segs

def build(spec):
    if spec.get('levels_mode'): return build_levels(spec)
    T = float(spec.get('timer', 5))
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.4, pad=0.3)]
    for i, lv in enumerate(spec['levels']):
        segs.append(dict(kind='intro', li=i, say=lv['say'], min=1.4, pad=0.2))
        segs.append(dict(kind='timer', li=i, min=T, pad=0))
        segs.append(dict(kind='found', li=i, say=lv.get('found_say', spec.get('found_say')), min=1.8, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.6, pad=0.7))
    return segs

def setup_levels(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.pos = []; prev = None
    for rd in ctx.spec['rounds']:
        while True:   # not on the border, not dead centre, and in another part of the board than the last answer
            x, y = r.randrange(rd['cols']), r.randrange(1, rd['rows'] - 1)
            zone = (int(3 * x / rd['cols']), int(3 * y / rd['rows']))
            if zone != (1, 1) and (prev is None or (zone[0] != prev[0] and zone[1] != prev[1])): break
        ctx.pos.append((x, y)); prev = zone
    print('odd cells (col,row)', [(x + 1, y + 1) for x, y in ctx.pos])

def setup(ctx):
    if ctx.spec.get('levels_mode'): return setup_levels(ctx)
    r = random.Random(ctx.spec.get('seed', 1)); ctx.pos = []
    for lv in ctx.spec['levels']:
        ctx.pos.append((r.randrange(lv['cols']), r.randrange(1, lv['rows'] - 1)))

def sfx(ctx):
    if ctx.spec.get('levels_mode'):
        out = [(0.0, 'boom', 0.5)]
        for s in ctx.tl:
            if s['kind'] == 'timer':
                if s['ri']: out.append((s['start'], 'whoosh', 0.6))
                for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
            else: out.append((s['start'], 'ding', 0.9))
        return out
    out = []
    for s in ctx.tl:
        if s['kind'] == 'intro': out.append((s['start'], 'whoosh', 0.7))
        if s['kind'] == 'timer':
            for k in range(int(round(s['end'] - s['start']))): out.append((s['start'] + k, 'tick' if k % 2 == 0 else 'tock', 0.9))
        if s['kind'] == 'found': out.append((s['start'], 'ding', 0.9))
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.6))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def grid(ctx, im, li, reveal_a=0.0, appear=1.0, t=0):
    lv = ctx.spec['levels'][li]; pal = ctx.pal
    cols, rows = lv['cols'], lv['rows']; gx0, gx1, gy0, gy1 = 70, W - 70, 430, 1520
    card(im, (gx0 - 20, gy0 - 20, gx1 + 20, gy1 + 20), lv.get('card', (250, 250, 250)), 40)
    d = ImageDraw.Draw(im)
    cw = (gx1 - gx0) / cols; ch = (gy1 - gy0) / rows
    fs = int(min(cw, ch) * lv.get('scale', 0.78)); f = font(ctx.spec.get('grid_font', 'inter_bold'), fs)
    ox, oy = ctx.pos[li]; col = lv.get('ink', (25, 25, 30))
    if lv.get('mode') == 'shade':
        # colour-vision variant (13 Dec): every dot is the same colour except one slightly different shade
        base_c, odd_c = tuple(lv['color']), tuple(lv['odd_color']); rr = min(cw, ch) * lv.get('dot', 0.40)
        bgc = lv.get('card', (250, 250, 250))
        for j in range(rows):
            for i in range(cols):
                k = (j * cols + i) / (cols * rows)
                if appear < 1 and k > appear: continue
                odd = (i, j) == (ox, oy); c = odd_c if odd else base_c
                if reveal_a > 0 and not odd: c = mix(c, bgc, 0.8 * reveal_a)
                x, y = gx0 + (i + 0.5) * cw, gy0 + (j + 0.5) * ch
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
        if reveal_a > 0:
            cx, cy = gx0 + (ox + 0.5) * cw, gy0 + (oy + 0.5) * ch; R = max(cw, ch) * (0.75 + 2.5 * (1 - ease_out(reveal_a)))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=lv.get('ring', (20, 20, 20)), width=10)
        return
    for j in range(rows):
        for i in range(cols):
            k = (j * cols + i) / (cols * rows)
            if appear < 1 and k > appear: continue
            odd = (i, j) == (ox, oy)
            ch_ = lv['odd'] if odd else lv['base']
            c = col
            if reveal_a > 0 and not odd: c = mix(col, lv.get('card', (250, 250, 250)), 0.75 * reveal_a)
            d.text((gx0 + (i + 0.5) * cw, gy0 + (j + 0.5) * ch), ch_, font=f, fill=c, anchor='mm')
    if reveal_a > 0:
        cx, cy = gx0 + (ox + 0.5) * cw, gy0 + (oy + 0.5) * ch; R = max(cw, ch) * (0.75 + 2.5 * (1 - ease_out(reveal_a)))
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(230, 30, 50), width=10)

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
_lay = {}
def level_layers(ctx, ri):
    """(everything, only the normal ones) as two cached images of the board."""
    if (id(ctx), ri) in _lay: return _lay[(id(ctx), ri)]
    rd = ctx.spec['rounds'][ri]; cols, rows = rd['cols'], rd['rows']; out = []
    cw, ch = (GX1 - GX0) / cols, (GY1 - GY0) / rows
    for with_odd in (True, False):
        im = Image.new('RGB', (GX1 - GX0, GY1 - GY0), tuple(rd.get('card', (250, 250, 252)))); d = ImageDraw.Draw(im)
        for j in range(rows):
            for i in range(cols):
                odd = (i, j) == ctx.pos[ri]
                if odd and not with_odd: continue
                x, y = (i + .5) * cw, (j + .5) * ch
                if rd.get('sprite'):
                    sp = sprite(rd, odd, min(cw, ch) * rd.get('scale', 0.94)); im.paste(sp, (int(x - sp.width / 2), int(y - sp.height / 2)), sp)
                else:
                    d.text((x, y), rd['odd'] if odd else rd['base'], font=font(ctx.spec.get('grid_font', 'inter_bold'), int(min(cw, ch) * rd.get('scale', .78))), fill=(25, 25, 30), anchor='mm')
        out.append(im)
    _lay[(id(ctx), ri)] = out; return out

def draw_levels(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im)
    full, normal = level_layers(ctx, ri); board = full
    if s['kind'] == 'reveal':
        a = 0.72 * clamp01(lt / 0.25); white = Image.new('RGB', full.size, tuple(rd.get('card', (250, 250, 252))))
        board = Image.blend(full, white, a)
        cw, ch = (GX1 - GX0) / rd['cols'], (GY1 - GY0) / rd['rows']; ox, oy = ctx.pos[ri]
        box = (int(ox * cw), int(oy * ch), int((ox + 1) * cw), int((oy + 1) * ch)); board.paste(full.crop(box), box[:2])
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=tuple(rd.get('card', (250, 250, 252))), outline=pal['acc'], width=7)
    im.paste(board, (GX0, GY0)); d = ImageDraw.Draw(im)
    if s['kind'] == 'reveal':
        cx, cy = GX0 + (ox + .5) * cw, GY0 + (oy + .5) * ch; R = max(cw, ch) * (0.72 + 2.2 * (1 - ease_out(lt / 0.35)))
        if rd.get('sprite'):      # zoomed copy next to the ring, so the difference is readable on a phone
            z = ease_back(clamp01((lt - 0.12) / 0.3)); zs = 250
            zx = min(max(cx, GX0 + 150), GX1 - 150); up = oy >= rd['rows'] / 2; zy = cy + (-1 if up else 1) * (R + 150) if lt > .3 else cy + (-1 if up else 1) * (max(cw, ch) * .72 + 150)
            if z > 0.02:
                q = zs * z / 2 + 14; d.rounded_rectangle((zx - q, zy - q, zx + q, zy + q), radius=30, fill=(255, 255, 255), outline=(230, 30, 50), width=9)
                scaled_paste(im, sprite(rd, True, zs), zx, zy, z); d = ImageDraw.Draw(im)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(230, 30, 50), width=11)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    def headline(text, size, sc):
        sp = text_sprite(text, 'anton', size, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, sc, maxw=820)
    if s['kind'] == 'timer':
        headline(level_headline(spec, ri, rd.get('find', 'FIND THE ODD ONE')), 100, level_pop(spec, lt)); d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt; ox, oy = shake(t, 5 if rem < 1.2 else 0); cx, cy = W / 2 + ox, 1652 + oy
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)), fill=(255, 255, 255))
    else:
        headline(rd.get('answer', 'HERE!'), 100, 1.0 + 0.18 * math.exp(-lt * 7)); d = ImageDraw.Draw(im)
        if rd.get('fact'):        # 31 Dec: a true fact as the reward of every level (label + one line)
            d.rounded_rectangle((60, 1578, W - 60, 1706), radius=36, fill=(255, 255, 255), outline=pal['acc'], width=6)
            d.text((W / 2, 1610), spec.get('fact_label', 'TRUE FACT'), font=font('archivo', 30), fill=(200, 30, 60), anchor='mm')
            size = 62; f = font('anton', size)
            while d.textlength(rd['fact'], font=f) > W - 180: size -= 2; f = font('anton', size)
            d.text((W / 2, 1662), rd['fact'], font=f, fill=(20, 20, 40), anchor='mm')
        else: d.text((W / 2, 1640), 'DID YOU FIND IT?', font=font('anton', 76), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    return im

def draw(ctx, t):
    if ctx.spec.get('levels_mode'): return draw_levels(ctx, t)
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im)
    if s['kind'] == 'hook' and spec.get('hook_preview', True):
        a = 0.88 + 0.12 * ease_back(lt / 0.45)
        grid(ctx, im, 0, t=t)
        sp = text_sprite(spec.get('hook_big', 'FIND IT'), 'anton', 170, pal['acc'], 12); scaled_paste(im, sp, W / 2 + 50, 265, a, maxw=760)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'archivo', W / 2, 1720, 940, 230, pal['fg'], start=72, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    if s['kind'] in ('hook', 'outro'):
        a = (0.82 + 0.18 * ease_back(lt / 0.45)) if s['kind'] == 'hook' else ease_back(lt / 0.45)
        big = spec.get('hook_big', 'FIND IT') if s['kind'] == 'hook' else spec.get('outro_big', '?/3')
        sp = text_sprite(big, 'anton', 260, pal['acc'], 12); scaled_paste(im, sp, W / 2, 680, a)
        text_block(d, spec['hook'] if s['kind'] == 'hook' else spec['outro'], 'archivo', W / 2, 1100, 920, 420, pal['fg'], start=92, stroke=6)
        return im
    li = s['li']; lv = spec['levels'][li]; n = len(spec['levels'])
    progress(d, ctx, li, n, y=140)
    d.text((W / 2, 230), lv['label'], font=font('anton', 76), fill=pal['acc'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    d.text((W / 2, 330), lv['task'], font=font('archivo', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    if s['kind'] == 'intro':
        grid(ctx, im, li, appear=ease_out(lt / 0.8), t=t)
    elif s['kind'] == 'timer':
        grid(ctx, im, li, t=t); d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt; ox, oy = shake(t, 5 if rem < 1.5 else 0)
        ring_timer(d, W / 2 + ox, 1700 + oy, 95, rem / T, pal['acc'] if rem > 1.5 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.4), 18, int(math.ceil(rem)), fill=pal['fg'])
    else:
        grid(ctx, im, li, reveal_a=clamp01(lt / 0.5), t=t)
        caption(ctx, im, t, cy=1700, size=80, fill=pal['fg'], hi=pal['acc'])
    return im
