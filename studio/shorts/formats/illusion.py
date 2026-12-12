"""mode "motion" (12 Dec): motion aftereffect / waterfall illusion — stare at a rotating spiral, then a still picture seems to move.
Default mode: negative afterimage illusion: stare at the dot on an inverted picture, then a grayscale picture looks coloured.
spec: scene (beach|mountains|balloons), stare (sec), intro_say, intro_text, stare_text, switch_say, switch_text, reveal_say, reveal_text, outro_say, outro_text
"""
BRAND_POS = None  # mascot would distract here
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from engine import W, H, font, mix, clamp01, ease_out, ease_back, text_block, text_sprite, scaled_paste, gradient, caption

def build(spec):
    S = float(spec.get('stare', 15))
    return [
        dict(kind='intro', say=spec['intro_say'], min=3.0, pad=0.4),
        dict(kind='stare', min=S, pad=0),
        dict(kind='switch', say=spec['switch_say'], min=6.0, pad=1.0),
        dict(kind='reveal', say=spec['reveal_say'], min=3.5, pad=0.6),
        dict(kind='outro', say=spec['outro_say'], min=2.5, pad=0.8),
    ]

def scene(kind, w=1080, h=1300, seed=1):
    r = random.Random(seed)
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    if kind == 'beach':
        im.paste(gradient((40, 110, 230), (255, 160, 60), w, int(h * 0.55)), (0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((w * 0.55, h * 0.18, w * 0.85, h * 0.18 + w * 0.3), fill=(255, 225, 40))
        d.rectangle((0, h * 0.55, w, h * 0.78), fill=(0, 120, 200))
        for k in range(8):
            y = h * 0.58 + k * 26; d.line((r.uniform(0, w * 0.3), y, r.uniform(w * 0.5, w), y), fill=(80, 190, 255), width=6)
        d.rectangle((0, h * 0.78, w, h), fill=(240, 200, 120))
        # palm tree
        d.polygon([(w * 0.16, h * 0.86), (w * 0.2, h * 0.86), (w * 0.27, h * 0.36), (w * 0.24, h * 0.36)], fill=(130, 80, 30))
        for a in range(0, 360, 50):
            ar = math.radians(a + 20)
            d.ellipse((w * 0.255 + math.cos(ar) * 120 - 110, h * 0.36 + math.sin(ar) * 60 - 34, w * 0.255 + math.cos(ar) * 120 + 110, h * 0.36 + math.sin(ar) * 60 + 34), fill=(20, 170, 60))
        d.ellipse((w * 0.62, h * 0.86, w * 0.78, h * 0.86 + 70), fill=(230, 40, 60))
    elif kind == 'mountains':
        im.paste(gradient((90, 170, 255), (190, 230, 255), w, h), (0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((w * 0.08, h * 0.08, w * 0.3, h * 0.08 + w * 0.22), fill=(255, 220, 30))
        d.polygon([(0, h * 0.7), (w * 0.3, h * 0.25), (w * 0.6, h * 0.7)], fill=(120, 80, 170))
        d.polygon([(w * 0.22, h * 0.36), (w * 0.3, h * 0.25), (w * 0.38, h * 0.36)], fill=(255, 255, 255))
        d.polygon([(w * 0.35, h * 0.7), (w * 0.72, h * 0.18), (w * 1.1, h * 0.7)], fill=(160, 60, 120))
        d.polygon([(w * 0.62, h * 0.32), (w * 0.72, h * 0.18), (w * 0.82, h * 0.32)], fill=(255, 255, 255))
        d.rectangle((0, h * 0.7, w, h), fill=(40, 180, 70))
        for k in range(14):
            x = r.uniform(0, w); y = r.uniform(h * 0.75, h * 0.97)
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=r.choice([(255, 60, 60), (255, 220, 0), (255, 120, 200)]))
    elif kind == 'balloons':
        im.paste(gradient((60, 150, 255), (150, 220, 255), w, h), (0, 0)); d = ImageDraw.Draw(im)
        cols = [(255, 40, 40), (255, 200, 0), (40, 200, 80), (160, 60, 255), (255, 110, 0), (0, 170, 255)]
        for k in range(9):
            x = r.uniform(120, w - 120); y = r.uniform(140, h - 300); c = cols[k % len(cols)]
            d.line((x, y + 120, x + r.uniform(-30, 30), y + 360), fill=(255, 255, 255), width=4)
            d.ellipse((x - 95, y - 120, x + 95, y + 120), fill=c)
    return im

def spiral(ctx, t):
    """Rotating logarithmic spiral (motion-aftereffect adapter). Rotation makes it seem to flow inward/outward."""
    th, lr = ctx.polar; spec = ctx.spec
    ph = spec.get('arms', 6) * (th + spec.get('spin', 2.2) * t) + spec.get('twist', 9.0) * lr
    v = np.clip(np.sin(ph) * 3.0, -1, 1)[..., None] * 0.5 + 0.5
    c1 = np.array(spec.get('spiral_c1', [255, 214, 10]), np.float32); c2 = np.array(spec.get('spiral_c2', [20, 20, 30]), np.float32)
    return Image.fromarray((c2 + (c1 - c2) * v).astype(np.uint8), 'RGB')

def setup(ctx):
    if ctx.spec.get('mode') == 'motion':
        y, x = np.mgrid[0:1300, 0:1080].astype(np.float32); x -= 540; y -= 650
        ctx.polar = (np.arctan2(y, x), np.log(np.hypot(x, y) + 8.0))
    sc = scene(ctx.spec.get('scene', 'beach'), seed=ctx.spec.get('seed', 1))
    ctx.col = sc; ctx.neg = ImageOps.invert(sc); ctx.gray = ImageOps.grayscale(sc).convert('RGB')

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'stare':
            for k in range(int(s['end'] - s['start'])): out.append((s['start'] + k, 'tick', 0.7))
        if s['kind'] == 'switch': out.append((s['start'], 'whoosh', 0.6))
        if s['kind'] == 'reveal': out.append((s['start'], 'reveal', 0.8))
    return out

def dot(d, x, y, r=14):
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(255, 255, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 20, 20))

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = Image.new('RGB', (W, H), (12, 12, 14)); d = ImageDraw.Draw(im)
    top, py = 0, 310
    motion = spec.get('mode') == 'motion'
    if motion and s['kind'] in ('intro', 'stare'):
        im.paste(spiral(ctx, t), (0, py)); d = ImageDraw.Draw(im)
        dot(d, W / 2, py + 650)
        if s['kind'] == 'intro':
            text_block(d, spec['intro_text'], 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
            caption(ctx, im, t, cy=1730, size=70, fill=(255, 255, 255), hi=(255, 214, 10))
        else:
            T = s['end'] - s['start']; rem = int(math.ceil(T - lt))
            text_block(d, spec['stare_text'], 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
            d.text((W / 2, 1760), str(rem), font=font('anton', 150), fill=(255, 214, 10), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
            bw = 800 * (lt / T); d.rectangle((140, 1640, 140 + bw, 1656), fill=(255, 214, 10))
    elif motion:
        im.paste(ctx.col, (0, py)); d = ImageDraw.Draw(im)
        if s['kind'] == 'switch': dot(d, W / 2, py + 650)
        txt = {'switch': spec['switch_text'], 'reveal': spec['reveal_text'], 'outro': spec['outro_text']}[s['kind']]
        text_block(d, txt, 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
        caption(ctx, im, t, cy=1730, size=70, fill=(255, 255, 255), hi=(255, 214, 10))
    elif s['kind'] == 'intro':
        im.paste(ctx.neg, (0, py)); d = ImageDraw.Draw(im)
        dot(d, W / 2, py + 650, 16 + 4 * math.sin(t * 6))
        text_block(d, spec['intro_text'], 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
        caption(ctx, im, t, cy=1730, size=70, fill=(255, 255, 255), hi=(255, 214, 10))
    elif s['kind'] == 'stare':
        im.paste(ctx.neg, (0, py)); d = ImageDraw.Draw(im)
        dot(d, W / 2, py + 650)
        T = s['end'] - s['start']; rem = int(math.ceil(T - lt))
        text_block(d, spec['stare_text'], 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
        d.text((W / 2, 1760), str(rem), font=font('anton', 150), fill=(255, 214, 10), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        bw = 800 * (lt / T); d.rectangle((140, 1640, 140 + bw, 1656), fill=(255, 214, 10))
    elif s['kind'] == 'switch':
        im.paste(ctx.gray, (0, py)); d = ImageDraw.Draw(im)
        dot(d, W / 2, py + 650)
        text_block(d, spec['switch_text'], 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
        caption(ctx, im, t, cy=1730, size=70, fill=(255, 255, 255), hi=(255, 214, 10))
    elif s['kind'] in ('reveal', 'outro'):
        a = ease_out(lt / 1.0) if s['kind'] == 'reveal' else 1
        im.paste(Image.blend(ctx.gray, ctx.col, a), (0, py)); d = ImageDraw.Draw(im)
        txt = spec['reveal_text'] if s['kind'] == 'reveal' else spec['outro_text']
        text_block(d, txt, 'anton', W / 2, 160, 980, 260, (255, 255, 255), start=96, stroke=5)
        caption(ctx, im, t, cy=1730, size=70, fill=(255, 255, 255), hi=(255, 214, 10))
    return im
