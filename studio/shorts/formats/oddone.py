"""Find-the-odd-one-out puzzle grids. spec: hook, hook_say, levels[{base, odd, cols, rows, say, label}], timer, found_say, outro, outro_say, grid_font"""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, card, shake

def build(spec):
    T = float(spec.get('timer', 5))
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.4, pad=0.3)]
    for i, lv in enumerate(spec['levels']):
        segs.append(dict(kind='intro', li=i, say=lv['say'], min=1.4, pad=0.2))
        segs.append(dict(kind='timer', li=i, min=T, pad=0))
        segs.append(dict(kind='found', li=i, say=lv.get('found_say', spec.get('found_say')), min=1.8, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.6, pad=0.7))
    return segs

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.pos = []
    for lv in ctx.spec['levels']:
        ctx.pos.append((r.randrange(lv['cols']), r.randrange(1, lv['rows'] - 1)))

def sfx(ctx):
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

def draw(ctx, t):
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
