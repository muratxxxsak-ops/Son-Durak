"""'I can read your mind' arithmetic trick on a chalkboard.
spec: hook, hook_say, steps[{op, text, say}], result, result_say, outro, outro_say"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption, gradient

def build(spec):
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.2, pad=0.25)]
    for i, st in enumerate(spec['steps']):
        segs.append(dict(kind='step', si=i, say=st['say'], min=st.get('min', 2.2), pad=st.get('pad', 0.7)))
    segs.append(dict(kind='drum', min=1.2, pad=0))
    segs.append(dict(kind='result', say=spec['result_say'], min=2.4, pad=0.3))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.3, pad=0.6))
    return segs

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'step': out.append((s['start'], 'pop', 0.8))
        if s['kind'] == 'drum':
            n = int((s['end'] - s['start']) / 0.08)
            for k in range(n): out.append((s['start'] + k * 0.08, 'tick', 0.35 + 0.5 * k / n))
        if s['kind'] == 'result': out += [(s['start'], 'boom', 0.8), (s['start'], 'reveal', 0.9)]
        if s['kind'] == 'hook': out.append((s['start'], 'swoosh_up', 1.0))
    return out

_bg = {}
def board(ctx):
    if id(ctx) in _bg: return _bg[id(ctx)]
    pal = ctx.pal; im = gradient(pal['bg1'], pal['bg2'], angle=10)
    noise = Image.effect_noise((W // 2, H // 2), 22).resize((W, H)).convert('RGB')
    im = Image.blend(im, noise, 0.06); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 40), fill=(120, 80, 40)); d.rectangle((0, H - 40, W, H), fill=(120, 80, 40))
    r = random.Random(3)
    for _ in range(40):  # chalk smudges
        x, y = r.uniform(0, W), r.uniform(100, H - 100); w = r.uniform(80, 240)
        d.line((x, y, x + w, y + r.uniform(-10, 10)), fill=mix(pal['bg1'], (255, 255, 255), 0.05), width=r.randint(6, 20))
    _bg[id(ctx)] = im; return im

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = board(ctx).copy(); d = ImageDraw.Draw(im)
    chalk = (245, 245, 235)
    if s['kind'] == 'hook':
        a = 0.85 + 0.15 * ease_back(lt / 0.4)
        # eye
        cx, cy = W / 2, 640
        d.ellipse((cx - 260, cy - 130, cx + 260, cy + 130), outline=chalk, width=12)
        px = cx + 60 * math.sin(t * 3)
        d.ellipse((px - 80, cy - 80, px + 80, cy + 80), fill=pal['acc']); d.ellipse((px - 34, cy - 34, px + 34, cy + 34), fill=(10, 10, 10))
        sp = text_sprite(spec.get('hook_big', 'MIND READ'), 'anton', 190, chalk, 0); scaled_paste(im, sp, W / 2, 980, a)
        text_block(d, spec['hook'], 'comic', W / 2, 1260, 900, 300, chalk, start=80)
        return im
    if s['kind'] in ('step', 'drum'):
        steps = spec['steps']; cur = s['si'] if s['kind'] == 'step' else len(steps) - 1
        y = 300
        for k in range(cur + 1):
            st = steps[k]; age = t - [x for x in ctx.tl if x['kind'] == 'step' and x['si'] == k][0]['start']
            a = ease_out(age / 0.3); col = chalk if k < cur or s['kind'] == 'drum' else pal['acc']
            op = st['op']
            d.rounded_rectangle((70, y, 320, y + 190), radius=36, outline=col, width=9)
            d.text((195, y + 95), op, font=font('inter_black', 96), fill=col, anchor='mm')
            f = font('comic', 72 if k == cur else 62)
            txt = st['text']; vis = txt[:max(1, int(len(txt) * clamp01(age / 0.6)))]
            from engine import wrap
            ls = wrap(vis, f, 680)
            for j, l in enumerate(ls): d.text((360, y + 95 + (j - (len(ls) - 1) / 2) * f.size * 1.1), l, font=f, fill=col, anchor='lm')
            y += 240
        caption(ctx, im, t, cy=1680, fname='comic', size=68, fill=chalk, hi=pal['acc'], stroke=5)
        if s['kind'] == 'drum':
            d.text((W / 2, y + 120), '. ' * (1 + int(lt * 6) % 3), font=font('anton', 150), fill=pal['acc'], anchor='mm')
        return im
    if s['kind'] == 'result':
        a = ease_back(lt / 0.45, 2.2)
        for k in range(14):
            ang = k / 14 * 2 * math.pi + t * 0.6
            d.line((W / 2 + math.cos(ang) * 300, 800 + math.sin(ang) * 300, W / 2 + math.cos(ang) * 520, 800 + math.sin(ang) * 520), fill=pal['acc'], width=10)
        sp = text_sprite(str(spec['result']), 'anton', 420, pal['acc'], 10); scaled_paste(im, sp, W / 2, 800, a)
        text_block(d, spec.get('result_text', 'YOUR NUMBER IS'), 'comic', W / 2, 360, 900, 200, chalk, start=90)
        caption(ctx, im, t, cy=1500, fname='comic', size=72, fill=chalk, hi=pal['acc'], stroke=5)
        return im
    text_block(d, spec['outro'], 'comic', W / 2, 880, 900, 500, chalk, start=110)
    caption(ctx, im, t, cy=1500, fname='comic', size=72, fill=chalk, hi=pal['acc'], stroke=5)
    return im
