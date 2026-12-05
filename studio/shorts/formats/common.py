import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import W, H, gradient, font, mix, clamp01, ease_out, ease_back, pill, text_block, text_sprite, scaled_paste

_bg = {}
def bg(ctx, t, style='blobs', angle=20):
    """Animated background. styles: blobs, grid, rays, plain, dots"""
    pal = ctx.pal; key = (id(ctx), style)
    if key not in _bg:
        base = gradient(pal['bg1'], pal['bg2'], angle=angle)
        r = random.Random(ctx.spec.get('seed', 1))
        blobs = [(r.uniform(0, W), r.uniform(0, H), r.uniform(180, 420), r.uniform(0, 6.28), r.uniform(0.15, 0.4)) for _ in range(6)]
        _bg[key] = (base, blobs)
    base, blobs = _bg[key]
    im = base.copy()
    if style == 'plain': return im
    ov = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if style == 'blobs':
        for i, (x, y, rad, ph, sp) in enumerate(blobs):
            cx = (x + math.sin(t * sp + ph) * 120) / 4; cy = (y + math.cos(t * sp * 0.8 + ph) * 160) / 4; rr = rad / 4
            c = pal['acc'] if i % 2 else pal['acc2']
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c + (38,))
        ov = ov.filter(ImageFilter.GaussianBlur(14))
    elif style == 'grid':
        off = (t * 40) % 60
        for x in range(-60, W + 60, 60):
            d.line(((x + off) / 4, 0, (x + off) / 4, H / 4), fill=pal['mut'] + (40,), width=1)
        for y in range(-60, H + 60, 60):
            d.line((0, (y + off) / 4, W / 4, (y + off) / 4), fill=pal['mut'] + (40,), width=1)
    elif style == 'rays':
        cx, cy = W / 8, H / 8 * 0.9
        for k in range(16):
            a0 = t * 0.25 + k * math.pi / 8; a1 = a0 + math.pi / 16
            pts = [(cx, cy), (cx + 900 * math.cos(a0), cy + 900 * math.sin(a0)), (cx + 900 * math.cos(a1), cy + 900 * math.sin(a1))]
            d.polygon(pts, fill=pal['fg'] + (16,))
    elif style == 'dots':
        r = random.Random(7)
        for k in range(60):
            x = r.uniform(0, W / 4); y = (r.uniform(0, H / 4) - t * r.uniform(5, 20)) % (H / 4); s = r.uniform(1, 3)
            d.ellipse((x - s, y - s, x + s, y + s), fill=pal['fg'] + (70,))
    ov = ov.resize((W, H), Image.BILINEAR)
    im.paste(ov, (0, 0), ov)
    return im

def progress(d, ctx, i, n, y=150, w=700):
    x0 = (W - w) / 2; gap = 14; seg = (w - gap * (n - 1)) / n
    for k in range(n):
        c = ctx.pal['acc'] if k < i else (ctx.pal['fg'] if k == i else ctx.pal['mut'])
        a = 255 if k <= i else 110
        pill(d, (x0 + k * (seg + gap), y, x0 + k * (seg + gap) + seg, y + 16), fill=c)

def ring_timer(d, cx, cy, r, frac, col, track, width=22, label=None, fnt='anton', fill=(255, 255, 255)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=track, width=width)
    if frac > 0.001:
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=col, width=width)
    if label is not None:
        d.text((cx, cy), str(label), font=font(fnt, int(r * 1.1)), fill=fill, anchor='mm')

def shake(t, amp=8, f=30):
    return amp * math.sin(t * f * 1.7), amp * math.cos(t * f * 1.3)

def card(im, box, fill, radius=40, shadow=True):
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0] + 8, box[1] + 14, box[2] + 8, box[3] + 14), radius=radius, fill=(0, 0, 0, 90))
        sh = sh.filter(ImageFilter.GaussianBlur(12)); im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, radius=radius, fill=fill)

def handle(d, ctx, text=None, y=1810):
    text = text or ctx.spec.get('handle', '')
    if text: d.text((W / 2, y), text, font=font('inter_semi', 34), fill=ctx.pal['mut'], anchor='mm')
