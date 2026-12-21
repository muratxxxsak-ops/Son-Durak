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

def race_overlay(ctx, im, t):
    """GROWTH.md §3 Color Race series: '#N' badge from frame 0, season leaderboard strip (every 7th race),
    and the 'Tomorrow: Race #N+1 · Subscribe' card in the last ~2.4 s before the loop fade."""
    spec = ctx.spec; n = spec.get('race_no')
    if not n: return im
    pal = ctx.pal; d = ImageDraw.Draw(im)
    lab = f'COLOR RACE #{n}'; f = font('archivo', 34); tw = d.textlength(lab, font=f)
    x0 = W - 60 - tw - 44; pill(d, (x0, 78, W - 60, 138), fill=(0, 0, 0)); d.text(((x0 + W - 60) / 2, 108), lab, font=f, fill=(255, 214, 10), anchor='mm')
    lb = spec.get('leaderboard')
    if lb and t < 2.6:
        a = 1.0 if t < 2.2 else clamp01((2.6 - t) / 0.4)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((60, 1808, W - 60, 1888), radius=36, fill=(0, 0, 0, int(200 * a)))
        txt = 'SEASON WINS:  ' + '  '.join(f"{e['name'].upper()} {e['wins']}" for e in lb)
        od.text((W / 2, 1848), txt, font=font('archivo', 34 if len(txt) < 46 else 30), fill=(255, 255, 255, int(255 * a)), anchor='mm')
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    # 21 Dec: end card off by default (retention: viewers left in the last ~3 s, broke the loop). GROWTH.md §B
    if not spec.get('end_card', False): return im
    tot = ctx.total; lf = float(spec.get('loop_fade', 0.4)); s0 = tot - lf - 2.2
    if t >= s0:
        a = ease_back((t - s0) / 0.35)
        sp = Image.new('RGBA', (960, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
        sd.rounded_rectangle((0, 0, 959, 149), radius=36, fill=(255, 30, 60, 240))
        sd.text((480, 48), f'TOMORROW: RACE #{n + 1}', font=font('anton', 58), fill=(255, 255, 255), anchor='mm')
        sd.text((480, 112), 'Subscribe to see if your color wins', font=font('archivo', 34), fill=(255, 255, 255), anchor='mm')
        scaled_paste(im, sp, W / 2, 1838, a, maxw=None)
    return im

def bell(d, cx, cy, s, fill=(255, 255, 255)):
    """Simple drawn bell icon (no emoji font needed)."""
    d.pieslice((cx - s, cy - s, cx + s, cy + s * 1.1), 180, 360, fill=fill)
    d.rectangle((cx - s, cy, cx + s, cy + s * 0.55), fill=fill)
    d.polygon([(cx - s * 1.25, cy + s * 0.75), (cx + s * 1.25, cy + s * 0.75), (cx + s, cy + s * 0.45), (cx - s, cy + s * 0.45)], fill=fill)
    d.ellipse((cx - s * 0.28, cy + s * 0.75, cx + s * 0.28, cy + s * 1.2), fill=fill)

def sub_card(text, sub, w=640, h=130, scale=1.0):
    sp = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(230, 25, 45, 245), outline=(255, 255, 255), width=4)
    bell(d, h * 0.55, h * 0.42, h * 0.2)
    d.text((h * 1.0, h * 0.36), text, font=font('anton', int(h * 0.42)), fill=(255, 255, 255), anchor='lm')
    d.text((h * 1.0, h * 0.74), sub, font=font('archivo', int(h * 0.2)), fill=(255, 235, 235), anchor='lm')
    return sp

def sub_nudge(ctx, im, t):
    """Mid-video subscribe card (12 Dec: user asked to invite viewers to subscribe in every video).
    Pops in at spec 'sub_at' (default 45% of the video) for 2.4 s. spec 'sub' = false disables it."""
    spec = ctx.spec
    if spec.get('sub') is False: return im
    t0 = float(spec.get('sub_at', ctx.total * 0.45)); dt = t - t0
    if not (0 <= dt < 2.4): return im
    a = ease_back(dt / 0.35) if dt < 2.0 else clamp01((2.4 - dt) / 0.4)
    pulse = 1 + 0.06 * math.sin(dt * 10) * (1 if 0.5 < dt < 1.6 else 0)
    sp = sub_card('SUBSCRIBE', spec.get('sub_text', 'New video every day'))
    scaled_paste(im, sp, W / 2, float(spec.get('sub_y', 1505)), a * pulse, maxw=None)
    return im
