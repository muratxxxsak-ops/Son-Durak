"""Rapid-fire facts with kinetic typography. spec: hook, hook_say, facts[{big, sub, say}], outro, outro_say, bg_style"""
import math
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, caption, gradient, PALETTES
from formats.common import bg

def build(spec):
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.2, pad=0.25)]
    for i, f in enumerate(spec['facts']):
        segs.append(dict(kind='fact', fi=i, say=f['say'], min=2.5, pad=0.35))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.4, pad=0.7))
    return segs

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'fact': out += [(s['start'], 'whoosh', 0.7), (s['start'] + 0.18, 'pop', 0.8)]
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.6))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

_g = {}
def fact_bg(ctx, i):
    k = (id(ctx), i)
    if k not in _g:
        pal = ctx.pal; cs = [(pal['bg1'], pal['bg2']), (pal['bg2'], pal['acc2']), (pal['bg1'], mix(pal['acc'], pal['bg1'], 0.55))]
        a, b = cs[i % len(cs)]; _g[k] = gradient(a, b, angle=25 + 40 * (i % 3))
    return _g[k]

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    if s['kind'] in ('hook', 'outro'):
        im = bg(ctx, t, spec.get('bg_style', 'rays')); d = ImageDraw.Draw(im)
        a = (0.82 + 0.18 * ease_back(lt / 0.45)) if s['kind'] == 'hook' else ease_back(lt / 0.45)
        big = spec.get('hook_big', 'TRUE?') if s['kind'] == 'hook' else spec.get('outro_big', '?')
        sp = text_sprite(big, 'anton', 280, pal['acc'], 12); scaled_paste(im, sp, W / 2, 640, a)
        text_block(d, spec['hook'] if s['kind'] == 'hook' else spec['outro'], 'anton', W / 2, 1050, 940, 420, pal['fg'], start=110, stroke=6)
        caption(ctx, im, t, cy=1500, size=80, fill=pal['fg'], hi=pal['acc'])
        return im
    i = s['fi']; f = spec['facts'][i]
    im = fact_bg(ctx, i).copy(); d = ImageDraw.Draw(im)
    # moving stripes for motion
    off = (t * 120) % 240
    for x in range(-480, W + 480, 240):
        d.polygon([(x + off, 0), (x + off + 60, 0), (x + off - 300, H), (x + off - 360, H)], fill=mix(pal['bg1'], pal['bg2'], 0.5 + 0.1 * (i % 2)))
    # index badge
    n = len(spec['facts'])
    d.ellipse((W / 2 - 80, 180, W / 2 + 80, 340), fill=pal['acc'])
    d.text((W / 2, 262), f"{i + 1}", font=font('anton', 110), fill=(0, 0, 0), anchor='mm')
    d.text((W / 2, 395), f['sub'].upper(), font=font('archivo', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    # big slam
    a = ease_back(lt / 0.35, 2.4); rot = (1 - clamp01(lt / 0.35)) * (-8 if i % 2 else 8)
    fnt, lines = None, None
    from engine import fit_text
    fnt, lines = fit_text(f['big'], 'anton', 960, 560, start=230, minsize=70, spacing=1.0)
    lay = Image.new('RGBA', (W, 640), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    lh = fnt.size * 1.0; y0 = 320 - lh * len(lines) / 2
    for k, l in enumerate(lines):
        ld.text((W / 2, y0 + k * lh + lh / 2), l, font=fnt, fill=pal['fg'], anchor='mm', stroke_width=12, stroke_fill=auto_stroke(pal['fg']))
    lay = lay.rotate(rot, resample=Image.BICUBIC)
    scaled_paste(im, lay, W / 2, 830, a)
    caption(ctx, im, t, cy=1380, size=84, fill=pal['fg'], hi=pal['acc'])
    # bottom progress dots
    for k in range(n):
        x = W / 2 + (k - (n - 1) / 2) * 50
        d.ellipse((x - 12, 1700 - 12, x + 12, 1700 + 12), fill=pal['acc'] if k <= i else mix(pal['fg'], pal['bg1'], 0.6))
    return im
