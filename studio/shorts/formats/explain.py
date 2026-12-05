"""Curiosity / science / mystery explainer with animated diagrams.
spec: beats[{say, big?, visual:{type, ...}}], outro, outro_say, bg_style
visual types: title, sun_spectrum, waves, scatter, sky (mode: day|sunset), dish, printout, counter, timeline, text, orbit, question
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, mix, clamp01, ease_out, ease_back, ease_in_out, text_block, text_sprite, scaled_paste, caption, gradient, auto_stroke
from formats.common import bg

def build(spec):
    segs = []
    for i, b in enumerate(spec['beats']):
        segs.append(dict(kind='beat', bi=i, say=b['say'], min=b.get('min', 1.8), pad=b.get('pad', 0.25)))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.2, pad=0.6))
    return segs

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'beat':
            v = ctx.spec['beats'][s['bi']]['visual']['type']
            out.append((s['start'], 'whoosh' if s['bi'] else 'boom', 0.6))
            if ctx.spec['beats'][s['bi']].get('reveal'): out.append((s['start'] + 0.2, 'reveal', 0.8))
        if s['kind'] == 'outro': out.append((s['start'], 'ding', 0.7))
    return out

C = dict(red=(255, 70, 70), orange=(255, 150, 40), yellow=(255, 220, 40), green=(60, 220, 110), blue=(60, 140, 255), indigo=(90, 80, 230), violet=(170, 80, 240))
SPEC_COLS = [C['red'], C['orange'], C['yellow'], C['green'], C['blue'], C['indigo'], C['violet']]

def panel(ctx, t, lt, v, im):
    d = ImageDraw.Draw(im); pal = ctx.pal; ty = v['type']; cx, cy = W / 2, 860
    a = ease_out(lt / 0.5)
    if ty == 'sun_spectrum':
        sx, sy = 230, 560; r = 110 + 6 * math.sin(t * 3)
        for k in range(12):
            ang = k / 12 * 2 * math.pi + t * 0.4
            d.line((sx + math.cos(ang) * (r + 15), sy + math.sin(ang) * (r + 15), sx + math.cos(ang) * (r + 55), sy + math.sin(ang) * (r + 55)), fill=C['yellow'], width=8)
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=C['yellow'])
        L = 700 * a
        d.polygon([(sx + 90, sy + 40), (sx + 90 + L * 0.45, sy + 230), (sx + 90 + L * 0.45, sy + 290)], fill=(255, 255, 240))
        if a > 0.4:
            for k, c in enumerate(SPEC_COLS):
                x0 = sx + 90 + L * 0.45; y0 = sy + 230 + k * 9
                d.polygon([(x0, y0), (x0 + 420 * a, 900 + k * 70), (x0 + 420 * a, 960 + k * 70), (x0, y0 + 9)], fill=c)
    elif ty == 'waves':
        for row, (col, lam, lab) in enumerate([(C['blue'], v.get('short', 70), v.get('short_label', 'BLUE: short waves')), (C['red'], v.get('long', 190), v.get('long_label', 'RED: long waves'))]):
            y = 640 + row * 420; pts = []
            for x in range(80, int(80 + 920 * a)):
                pts.append((x, y + 80 * math.sin((x - t * 220) / lam * 2 * math.pi)))
            if len(pts) > 1: d.line(pts, fill=col, width=14, joint='curve')
            d.text((W / 2, y + 160), lab, font=font('archivo', 56), fill=pal['fg'], anchor='mm', stroke_width=4, stroke_fill=auto_stroke(pal['fg']))
    elif ty == 'scatter':
        r = random.Random(4)
        mols = [(r.uniform(120, 960), r.uniform(450, 1250)) for _ in range(26)]
        for (x, y) in mols: d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=mix(pal['fg'], pal['bg1'], 0.5))
        # incoming white beam
        d.line((0, 850, W, 850), fill=(255, 255, 230), width=10)
        for k in range(40):
            rr = random.Random(k); x0, y0 = rr.choice(mols); ang = rr.uniform(0, 2 * math.pi); ph = (t * 1.3 + rr.random()) % 1.0
            px, py = x0 + math.cos(ang) * 300 * ph, y0 + math.sin(ang) * 300 * ph
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=C['blue'])
    elif ty == 'sky':
        top = (40, 120, 255) if v.get('mode') == 'day' else (60, 40, 120); bot = (150, 210, 255) if v.get('mode') == 'day' else (255, 120, 40)
        k = ease_in_out(lt / 1.5) if v.get('animate') else 1
        g = gradient(mix((40, 120, 255), top, k), mix((150, 210, 255), bot, k), W, 900); im.paste(g, (0, 420)); d = ImageDraw.Draw(im)
        sy = 600 + (520 * k if v.get('mode') == 'sunset' else 0)
        sc = mix((255, 240, 120), (255, 110, 40), k if v.get('mode') == 'sunset' else 0)
        d.ellipse((W / 2 - 90, sy - 90, W / 2 + 90, sy + 90), fill=sc)
        d.rectangle((0, 1250, W, 1320), fill=(30, 30, 50))
    elif ty == 'dish':
        x0, y0 = 300, 1150
        d.polygon([(x0 - 40, y0 + 150), (x0 + 40, y0 + 150), (x0 + 10, y0), (x0 - 10, y0)], fill=pal['mut'])
        d.chord((x0 - 240, y0 - 300, x0 + 240, y0 + 20), 0, 180, fill=pal['fg'])
        d.line((x0 - 200, y0 - 150, x0 + 60, y0 - 250), fill=pal['fg'], width=6); d.line((x0 + 200, y0 - 150, x0 + 60, y0 - 250), fill=pal['fg'], width=6)
        d.ellipse((x0 + 44, y0 - 266, x0 + 76, y0 - 234), fill=pal['acc'])
        for k in range(5):
            rr = ((t * 160 + k * 90) % 450)
            d.arc((x0 + 60 - rr, y0 - 250 - rr, x0 + 60 + rr, y0 - 250 + rr), 290, 340, fill=pal['acc'], width=8)
        d.ellipse((900, 520, 920, 540), fill=(255, 255, 255))
    elif ty == 'printout':
        cols = v['cols']; hi = v.get('hi')
        card = Image.new('RGB', (860, 820), (245, 242, 225)); cd = ImageDraw.Draw(card)
        for y in range(0, 820, 40): cd.line((0, y, 860, y), fill=(225, 230, 210), width=2)
        f = font('mono', 58); rows = len(cols[0])
        shown = int(rows * clamp01(lt / 1.2)) + 1
        for j in range(min(rows, shown)):
            for i, c in enumerate(cols):
                ch = c[j]; col = (30, 30, 30)
                cd.text((90 + i * 130, 80 + j * 64), ch, font=f, fill=col, anchor='mm')
        if hi is not None and lt > 1.3:
            i = hi[0]; j0, j1 = hi[1], hi[2]
            cd.rounded_rectangle((90 + i * 130 - 42, 80 + j0 * 64 - 40, 90 + i * 130 + 42, 80 + j1 * 64 + 40), radius=40, outline=(220, 30, 40), width=7)
            cd.text((90 + i * 130 + 70, 80 + j0 * 64), v.get('note', 'Wow!'), font=font('comic', 80), fill=(220, 30, 40), anchor='lm')
        card = card.rotate(-2, resample=Image.BICUBIC, expand=True, fillcolor=pal['bg1'])
        im.paste(card, (int(W / 2 - card.size[0] / 2), 440))
    elif ty == 'counter':
        val = v['value'] * ease_out(lt / v.get('dur', 1.2))
        txt = v.get('fmt', '{:,.0f}').format(val) + v.get('suffix', '')
        sp = text_sprite(txt, 'anton', 300, pal['acc'], 12); scaled_paste(im, sp, cx, 820, 1.0, maxw=980)
        d.text((cx, 1060), v.get('label', ''), font=font('archivo', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    elif ty == 'timeline':
        y = 860; x0, x1 = 220, 860
        d.line((x0, y, x1, y), fill=pal['fg'], width=8)
        marks = v['marks']; n = len(marks)
        for k, (lab, sub) in enumerate(marks):
            x = x0 + (x1 - x0) * k / max(1, n - 1); on = lt > 0.35 * k
            d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=pal['acc'] if on else pal['mut'])
            if on:
                d.text((x, y - 70), lab, font=font('anton', 70), fill=pal['fg'], anchor='mm')
                d.text((x, y + 70), sub, font=font('archivo', 32), fill=pal['mut'], anchor='mm')
    elif ty == 'orbit':
        R = 300; d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=pal['mut'], width=4)
        d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=C['yellow'])
        ang = t * v.get('speed', 1.0); px, py = cx + math.cos(ang) * R, cy + math.sin(ang) * R
        d.ellipse((px - 40, py - 40, px + 40, py + 40), fill=tuple(v.get('color', C['orange'])))
    elif ty == 'question':
        sp = text_sprite('?', 'anton', 600, pal['acc'], 14); scaled_paste(im, sp, cx, 820, 0.9 + 0.08 * math.sin(t * 4))
    elif ty == 'title':
        sp = text_sprite(v.get('icon', '?'), 'anton', 360, pal['acc'], 12); scaled_paste(im, sp, cx, 760, 0.88 + 0.12 * ease_back(lt / 0.4))
    return im

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im)
    if s['kind'] == 'outro':
        text_block(d, spec['outro'], 'anton', W / 2, 860, 940, 520, pal['fg'], start=120, stroke=7)
        caption(ctx, im, t, cy=1500, size=80, fill=pal['fg'], hi=pal['acc'])
        return im
    b = spec['beats'][s['bi']]
    im = panel(ctx, t, lt, b['visual'], im); d = ImageDraw.Draw(im)
    if b.get('big'):
        a = (0.88 + 0.12 * ease_back(lt / 0.35)) if s['bi'] == 0 else ease_back(lt / 0.35)
        lay = Image.new('RGBA', (W, 380), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        text_block(ld, b['big'], 'anton', W / 2, 190, 960, 360, pal['fg'], start=130, stroke=8)
        scaled_paste(im, lay, W / 2, 290, a, maxw=None)
    caption(ctx, im, t, cy=1480, size=78, fill=pal['fg'], hi=pal['acc'])
    return im
