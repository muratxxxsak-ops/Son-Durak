"""Riddles on a notebook page with a think-timer. spec: hook, hook_say, riddles[{q, say?, a, a_say?}], timer, outro, outro_say"""
import math
from PIL import Image, ImageDraw
from engine import W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption, auto_stroke

def build(spec):
    T = float(spec.get('timer', 5))
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.0, pad=0.25)]
    for i, r in enumerate(spec['riddles']):
        segs.append(dict(kind='q', ri=i, say=r.get('say', r['q']), min=1.5, pad=0.2))
        segs.append(dict(kind='think', ri=i, min=T, pad=0))
        segs.append(dict(kind='ans', ri=i, say=r.get('a_say', r['a']), min=1.7, pad=0.35))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.4, pad=0.6))
    return segs

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'q': out.append((s['start'], 'swoosh_up', 1.0))
        if s['kind'] == 'think':
            for k in range(int(round(s['end'] - s['start']))): out.append((s['start'] + k, 'tock', 0.7))
        if s['kind'] == 'ans': out.append((s['start'], 'reveal', 0.8))
        if s['kind'] == 'hook': out.append((s['start'], 'pop', 0.9))
    return out

_page = {}
def page(ctx):
    if id(ctx) in _page: return _page[id(ctx)]
    pal = ctx.pal; im = Image.new('RGB', (W, H), pal['bg1']); d = ImageDraw.Draw(im)
    for y in range(260, H, 78): d.line((0, y, W, y), fill=mix(pal['bg1'], pal['acc2'], 0.18), width=3)
    d.line((130, 0, 130, H), fill=mix(pal['bg1'], pal['acc'], 0.45), width=4)
    for y in (420, 960, 1500): d.ellipse((40, y - 22, 84, y + 22), fill=mix(pal['bg1'], (0, 0, 0), 0.12))
    _page[id(ctx)] = im; return im

def bulb(d, cx, cy, s, on, pal):
    glow = (255, 214, 10) if on else mix(pal['bg1'], pal['mut'], 0.5)
    if on:
        for k in range(10):
            a = k / 10 * 2 * math.pi
            d.line((cx + math.cos(a) * s * 1.25, cy - s * 0.2 + math.sin(a) * s * 1.25, cx + math.cos(a) * s * 1.6, cy - s * 0.2 + math.sin(a) * s * 1.6), fill=glow, width=8)
    d.ellipse((cx - s, cy - s * 1.2, cx + s, cy + s * 0.8), fill=glow, outline=pal['fg'], width=6)
    d.rectangle((cx - s * 0.45, cy + s * 0.75, cx + s * 0.45, cy + s * 1.3), fill=pal['mut'], outline=pal['fg'], width=5)

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = page(ctx).copy(); d = ImageDraw.Draw(im)
    if s['kind'] == 'hook' and spec.get('hook_preview', True):
        a = 0.85 + 0.15 * ease_back(lt / 0.4)
        sp = text_sprite(spec.get('hook_big', '3 RIDDLES'), 'comic', 150, pal['acc'], 6); scaled_paste(im, sp, W / 2, 230, a)
        r0 = spec['riddles'][0]
        note = Image.new('RGBA', (880, 620), tuple(spec.get('note_color', (255, 236, 130))) + (255,)); nd = ImageDraw.Draw(note)
        from engine import fit_text
        f, ls = fit_text(r0['q'], 'comic', 780, 520, start=80, minsize=40)
        lh = f.size * 1.15; y0 = 310 - lh * len(ls) / 2
        for k, l in enumerate(ls): nd.text((440, y0 + k * lh + lh / 2), l, font=f, fill=(30, 30, 35), anchor='mm')
        note = note.rotate(-2, resample=Image.BICUBIC, expand=True); scaled_paste(im, note, W / 2, 680, 1.0)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'comic', W / 2, 1250, 880, 300, pal['fg'], start=80)
        return im
    if s['kind'] in ('hook', 'outro'):
        a = (0.85 + 0.15 * ease_back(lt / 0.4)) if s['kind'] == 'hook' else ease_back(lt / 0.4)
        bulb(d, W / 2, 560, 120, True, pal)
        sp = text_sprite(spec.get('hook_big', '3 RIDDLES') if s['kind'] == 'hook' else spec.get('outro_big', '?/3'), 'comic', 170, pal['acc'], 6)
        scaled_paste(im, sp, W / 2, 900, a)
        text_block(d, spec['hook'] if s['kind'] == 'hook' else spec['outro'], 'comic', W / 2, 1200, 880, 360, pal['fg'], start=86)
        return im
    i = s['ri']; r = spec['riddles'][i]; n = len(spec['riddles'])
    d.text((W / 2, 200), f"RIDDLE {i + 1}/{n}", font=font('comic', 70), fill=pal['acc'], anchor='mm')
    qs = [x for x in ctx.tl if x['kind'] == 'q' and x['ri'] == i][0]['start']
    ap = ease_out((t - qs) / 0.4)
    # sticky note
    note = Image.new('RGBA', (880, 620), tuple(ctx.spec.get('note_color', (255, 236, 130))) + (255,))
    nd = ImageDraw.Draw(note)
    from engine import fit_text
    f, ls = fit_text(r['q'], 'comic', 780, 520, start=80, minsize=40)
    lh = f.size * 1.15; y0 = 310 - lh * len(ls) / 2
    for k, l in enumerate(ls): nd.text((440, y0 + k * lh + lh / 2), l, font=f, fill=(30, 30, 35), anchor='mm')
    note = note.rotate(-2 + 4 * (i % 2), resample=Image.BICUBIC, expand=True)
    scaled_paste(im, note, W / 2, 680 + (1 - ap) * 300, 0.6 + 0.4 * ap)
    d = ImageDraw.Draw(im)
    if s['kind'] == 'think':
        T = s['end'] - s['start']; rem = T - lt
        bulb(d, W / 2, 1240, 90, False, pal)
        d.text((W / 2, 1480), spec.get('think_label', 'THINK...'), font=font('comic', 80), fill=pal['fg'], anchor='mm')
        d.text((W / 2, 1640), str(int(math.ceil(rem))), font=font('comic', 150), fill=pal['acc'], anchor='mm')
    elif s['kind'] == 'ans':
        bulb(d, W / 2, 1200, 90, True, pal)
        sp = text_sprite(r['a'].upper(), 'comic', 120, pal['acc'], 6)
        scaled_paste(im, sp, W / 2, 1460, ease_back(lt / 0.35), maxw=960)
        caption(ctx, im, t, cy=1680, fname='comic', size=70, fill=pal['fg'], hi=pal['acc'], stroke=5)
    return im
