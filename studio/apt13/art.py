"""Köydeki Son Ev – çizim kiti (ışıklı silüet tarzı). 1080x1920 koordinatlarla çizilir, 2x süper örneklenir."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, K = 1080, 1920, 2
G = '/usr/share/fonts/truetype/google-fonts/ofl/'
FONT = {'title': G + 'archivoblack/ArchivoBlack-Regular.ttf', 'bold': G + 'firasans/FiraSans-Bold.ttf',
        'serif': G + 'gelasio/Gelasio-Italic[wght].ttf', 'mono': '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'}
def F(k, s): return ImageFont.truetype(FONT[k], int(s * K))

# ---------------------------------------------------------------- canvas helpers
def new(col=(0, 0, 0, 0)): return Image.new('RGBA', (W * K, H * K), col)
class D:
    def __init__(s, im): s.im = im; s.d = ImageDraw.Draw(im)
    def P(s, pts): return [(x * K, y * K) for x, y in pts]
    def poly(s, pts, fill): s.d.polygon(s.P(pts), fill=fill)
    def ell(s, b, fill=None, outline=None, width=1): s.d.ellipse([v * K for v in b], fill=fill, outline=outline, width=int(width * K))
    def rect(s, b, fill=None, outline=None, width=1): s.d.rectangle([v * K for v in b], fill=fill, outline=outline, width=int(width * K))
    def rrect(s, b, r, fill=None, outline=None, width=1): s.d.rounded_rectangle([v * K for v in b], int(r * K), fill=fill, outline=outline, width=int(width * K))
    def line(s, pts, fill, width):
        w = max(1, int(width * K)); s.d.line(s.P(pts), fill=fill, width=w, joint='curve')
        r = w / 2
        for x, y in s.P([pts[0], pts[-1]]): s.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    def text(s, xy, t, font, fill, anchor='mm'): s.d.text((xy[0] * K, xy[1] * K), t, font=font, fill=fill, anchor=anchor)
    def arc(s, b, a0, a1, fill, width): s.d.arc([v * K for v in b], a0, a1, fill=fill, width=int(width * K))

def grad(stops, h=H, w=W):
    """vertical gradient: stops=[(pos 0..1, (r,g,b)), ...]"""
    t = np.linspace(0, 1, h * K)
    ch = [np.interp(t, [p for p, _ in stops], [c[i] for _, c in stops]) for i in range(3)]
    a = np.stack(ch, 1)[:, None, :].repeat(w * K, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGB').convert('RGBA')

def noise(w, h, scale, seed, octaves=4):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        sw, sh = max(2, int(w / scale * 2 ** o)), max(2, int(h / scale * 2 ** o))
        n = Image.fromarray((r.random((sh, sw)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(n, np.float32) / 255 * amp; tot += amp; amp *= 0.5
    return acc / tot

def glow(cx, cy, r, color, alpha=200, power=2.0):
    """full-canvas radial glow layer"""
    x0, y0 = int((cx - r) * K), int((cy - r) * K); size = int(2 * r * K)
    yy, xx = np.mgrid[0:size, 0:size]; d = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    a = (np.clip(1 - d, 0, 1) ** power * alpha).astype(np.uint8)
    spr = np.zeros((size, size, 4), np.uint8); spr[..., :3] = color; spr[..., 3] = a
    lay = new(); lay.alpha_composite(Image.fromarray(spr, 'RGBA'), (0, 0)) if False else None
    lay = new(); paste(lay, Image.fromarray(spr, 'RGBA'), x0, y0); return lay
def paste(base, spr, x, y):
    x, y = int(x), int(y); sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(spr.width, base.width - x), min(spr.height, base.height - y)
    if sx1 > sx0 and sy1 > sy0: base.alpha_composite(spr.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))

def fog_layer(y0, y1, color, alpha, seed, scale=260, soft=0.5):
    h = (y1 - y0) * K; n = noise(W * K // 4, h // 4, scale / 4, seed)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W * K, h), Image.BICUBIC), np.float32) / 255
    t = np.linspace(0, 1, h)[:, None]; band = np.sin(np.pi * t) ** soft
    a = np.clip((n - 0.35) * 2.2, 0, 1) * band * alpha
    arr = np.zeros((h, W * K, 4), np.uint8); arr[..., :3] = color; arr[..., 3] = a.astype(np.uint8)
    lay = new(); lay.alpha_composite(Image.fromarray(arr, 'RGBA'), (0, y0 * K)); return lay

def stars(im, n, ymax, seed):
    d = D(im); r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, ymax); s = r.choice([0.8, 1.1, 1.5, 2.2])
        d.ell([x, y, x + s, y + s], fill=(255, 250, 235, r.randint(60, 220)))

def finish(im, grain=7, vign=0.55, seed=1):
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2, 0, 1)
    a *= (1 - vign * v)[..., None]
    a += np.random.default_rng(seed).normal(0, grain, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- landscape pieces
def ridge(d, base, amp, color, seed, rough=1.0, x0=-20, x1=W + 20):
    r = random.Random(seed); pts = []; ph = [r.uniform(0, 6.28) for _ in range(6)]
    for x in range(x0, x1 + 1, 6):
        y = base - amp * (0.55 * math.sin(x / 260 + ph[0]) + 0.3 * math.sin(x / 110 + ph[1]) + 0.15 * rough * math.sin(x / 37 + ph[2]))
        pts.append((x, y))
    d.poly([(x0, H)] + pts + [(x1, H)], fill=color); return pts

def pine(d, x, y, h, color, r):
    w = h * 0.32; layers = 7
    d.rect([x - h * 0.02, y - h * 0.12, x + h * 0.02, y], fill=color)
    for i in range(layers):
        t = i / layers; ty = y - h * 0.1 - h * 0.9 * t; bw = w * (1 - t) ** 0.9 * r.uniform(0.85, 1.15)
        d.poly([(x - bw, ty), (x, ty - h * 0.22), (x + bw, ty), (x + bw * 0.4, ty - h * 0.04), (x - bw * 0.4, ty - h * 0.04)], fill=color)

def dead_tree(d, x, y, h, color, r, depth=7, width=None, ang=-90):
    width = width or h * 0.07
    def br(x, y, a, ln, wd, dp):
        if dp == 0 or ln < 3: return
        x2 = x + ln * math.cos(math.radians(a)); y2 = y + ln * math.sin(math.radians(a))
        d.line([(x, y), (x2, y2)], fill=color, width=max(0.6, wd))
        n = 2 if dp > 2 else r.choice([1, 2, 2, 3])
        for k in range(n):
            na = a + r.uniform(-38, 38) + (k - (n - 1) / 2) * r.uniform(12, 30)
            br(x2, y2, na, ln * r.uniform(0.62, 0.8), wd * 0.66, dp - 1)
    br(x, y, ang + r.uniform(-4, 4), h * 0.34, width, depth)

def forest_band(d, y, hmin, hmax, color, seed, density=26, kind='pine'):
    r = random.Random(seed); x = -40
    while x < W + 40:
        h = r.uniform(hmin, hmax)
        if kind == 'pine': pine(d, x, y + r.uniform(-6, 6), h, color, r)
        else: dead_tree(d, x, y, h, color, r, depth=6)
        x += r.uniform(density * 0.5, density * 1.4)

# ---------------------------------------------------------------- figures (silhouette with joints)
def limb(d, pts, w, col): d.line(pts, fill=col, width=w)
def figure(im, x, y, h, pose='stand', col=(8, 8, 12, 255), rim=None, rim_dir=(1, 0), extra=None, face=None):
    """y = feet ground. h = full height. pose: stand / walk / carry / child / sit_window. extra: dict hair/coat/accent."""
    extra = extra or {}
    layers = []
    def build(c, dx=0, dy=0):
        lay = new(); d = D(lay); s = h / 100.0
        X = lambda v: x + v * s + dx; Y = lambda v: y - v * s + dy
        head_r = 7.2 * s if pose != 'child' else 8.8 * s
        neck = (X(0), Y(84)); hip = (X(0), Y(48))
        if pose in ('stand', 'carry', 'child', 'back'):
            lf, rf = (X(-6), Y(0)), (X(6), Y(0)); lk, rk = (X(-5), Y(25)), (X(5), Y(25))
        elif pose == 'walk':
            lf, rf = (X(-14), Y(0)), (X(10), Y(1)); lk, rk = (X(-7), Y(25)), (X(7), Y(26))
        # legs
        lw = 6.2 * s
        if pose != 'sit_window':
            limb(d, [(X(-3.5), Y(48)), lk, lf], lw, c); limb(d, [(X(3.5), Y(48)), rk, rf], lw, c)
            d.ell([lf[0] - 4.5 * s, lf[1] - 3 * s, lf[0] + 6 * s, lf[1] + 1.2 * s], fill=c); d.ell([rf[0] - 4.5 * s, rf[1] - 3 * s, rf[0] + 6 * s, rf[1] + 1.2 * s], fill=c)
        # torso
        sw = 12.5 * s if pose != 'child' else 11 * s
        coat = extra.get('coat')
        if coat == 'raincoat':
            d.poly([(X(-sw / s * 0.85), Y(82)), (X(sw / s * 0.85), Y(82)), (X(15), Y(34)), (X(-15), Y(34))], fill=extra.get('coat_col', c))
            d.ell([X(-9), Y(91), X(9), Y(78)], fill=extra.get('coat_col', c))   # hood behind head
        elif coat == 'long':
            d.poly([(X(-11), Y(83)), (X(11), Y(83)), (X(14), Y(22)), (X(-14), Y(22))], fill=c)
        elif coat == 'dress':
            d.poly([(X(-8), Y(82)), (X(8), Y(82)), (X(17), Y(22)), (X(-17), Y(22))], fill=extra.get('coat_col', c))
        else:
            d.poly([(X(-11), Y(83)), (X(11), Y(83)), (X(9), Y(46)), (X(-9), Y(46))], fill=c)
        d.rrect([X(-sw / s), Y(86), X(sw / s), Y(78)], 4 * s, fill=extra.get('coat_col', c) if coat in ('raincoat', 'dress') else c)
        # arms
        aw = 4.8 * s
        if pose == 'carry':
            limb(d, [(X(-11), Y(82)), (X(-12), Y(66)), (X(-3), Y(60))], aw, c); limb(d, [(X(11), Y(82)), (X(12), Y(66)), (X(3), Y(60))], aw, c)
            d.rrect([X(-14), Y(74), X(14), Y(54)], 2 * s, fill=c)   # box
        elif pose == 'walk':
            limb(d, [(X(-11), Y(82)), (X(-15), Y(66)), (X(-14), Y(52))], aw, c); limb(d, [(X(11), Y(82)), (X(14), Y(66)), (X(18), Y(53))], aw, c)
        elif pose == 'hold_hand':
            pass
        else:
            limb(d, [(X(-11), Y(82)), (X(-13), Y(65)), (X(-12), Y(50))], aw, c)
            ra = extra.get('right_arm')
            if ra: limb(d, [(X(11), Y(82))] + [(X(a), Y(b)) for a, b in ra], aw, c)
            else: limb(d, [(X(11), Y(82)), (X(13), Y(65)), (X(12), Y(50))], aw, c)
        # neck + head
        d.rect([X(-2.2), Y(90), X(2.2), Y(82)], fill=c)
        hx, hy = X(extra.get('head_dx', 0)), Y(95 if pose != 'child' else 94)
        d.ell([hx - head_r * 0.92, hy - head_r * 1.05, hx + head_r * 0.92, hy + head_r * 1.05], fill=c)
        hair = extra.get('hair')
        if hair == 'bob':
            d.ell([hx - head_r * 1.15, hy - head_r * 1.2, hx + head_r * 1.15, hy + head_r * 0.7], fill=c)
            d.rect([hx - head_r * 1.15, hy - head_r * 0.2, hx + head_r * 1.15, hy + head_r * 0.75], fill=c)
        elif hair == 'ponytail':
            d.line([(hx + head_r * 0.6, hy - head_r * 0.6), (hx + head_r * 1.5, hy + head_r * 0.2), (hx + head_r * 1.3, hy + head_r * 1.6)], fill=c, width=head_r * 0.55)
        elif hair == 'braid':
            pts = [(hx, hy + head_r * 0.5), (hx + head_r * 0.2, hy + head_r * 2.2), (hx - head_r * 0.15, hy + head_r * 3.8), (hx + head_r * 0.1, hy + head_r * 5.2)]
            d.line(pts, fill=c, width=head_r * 0.42)
            for k in range(1, 9):
                t = k / 9; px = pts[0][0] + (pts[-1][0] - pts[0][0]) * t + math.sin(t * 9) * head_r * 0.12; py = pts[0][1] + (pts[-1][1] - pts[0][1]) * t
                d.ell([px - head_r * 0.27, py - head_r * 0.2, px + head_r * 0.27, py + head_r * 0.2], fill=c)
        elif hair == 'beanie':
            d.chord([0, 0, 0, 0], 0, 0) if False else None
            d.ell([hx - head_r * 1.0, hy - head_r * 1.35, hx + head_r * 1.0, hy + head_r * 0.2], fill=c)
            d.rect([hx - head_r * 1.02, hy - head_r * 0.55, hx + head_r * 1.02, hy - head_r * 0.15], fill=c)
        if extra.get('toy'):   # bunny in left hand
            tx, ty = X(-12), Y(50)
            d.ell([tx - 4 * s, ty - 2 * s, tx + 4 * s, ty + 7 * s], fill=c); d.ell([tx - 3 * s, ty - 7 * s, tx + 3 * s, ty - 1 * s], fill=c)
            d.line([(tx - 1.5 * s, ty - 6 * s), (tx - 2.5 * s, ty - 13 * s)], fill=c, width=1.6 * s); d.line([(tx + 1.5 * s, ty - 6 * s), (tx + 4.5 * s, ty - 9 * s)], fill=c, width=1.6 * s)
        if extra.get('bell'):
            bx, by = X(13), Y(48); d.poly([(bx - 3 * s, by + 4 * s), (bx + 3 * s, by + 4 * s), (bx + 2 * s, by - 2 * s), (bx - 2 * s, by - 2 * s)], fill=extra.get('bell_col', c))
        return lay, (hx, hy, head_r)
    if rim:
        rl, _ = build(rim + (255,), 0, 0)
        layers.append(rl.filter(ImageFilter.GaussianBlur(1.2 * K)))
    body, headinfo = build(col, -rim_dir[0] * 1.6 * h / 100 if rim else 0, -rim_dir[1] * 1.0 * h / 100 if rim else 0)
    for l in layers: im.alpha_composite(l)
    im.alpha_composite(body)
    if extra.get('accent'):     # coloured coat lit faintly (Ada's yellow raincoat)
        acc, _ = build(extra['accent'] + (int(extra.get('accent_a', 150)),), -rim_dir[0] * 1.6 * h / 100 if rim else 0, 0)
        mask = Image.new('L', acc.size, 0)
        dd = ImageDraw.Draw(mask); s = h / 100.0
        X = lambda v: (x + v * s) * K; Y = lambda v: (y - v * s) * K
        dd.polygon([(X(-14), Y(90)), (X(14), Y(90)), (X(18), Y(30)), (X(-18), Y(30))], fill=255)
        acc.putalpha(ImageChops.multiply(acc.getchannel('A'), mask)); im.alpha_composite(acc)
    if face == 'eyes':
        hx, hy, r_ = headinfo; d = D(im)
        for ex in (-0.35, 0.35): d.ell([hx + ex * r_ - r_ * 0.16, hy - r_ * 0.12, hx + ex * r_ + r_ * 0.16, hy + r_ * 0.12], fill=(235, 240, 245, 255))
    return headinfo

# ---------------------------------------------------------------- objects
def house(d, x, y, w, h, col, win_col=None, lit=None, seed=3, ruined=False):
    """two-storey old village house, ground at y, left x"""
    r = random.Random(seed)
    d.rect([x, y - h, x + w, y], fill=col)
    d.poly([(x - w * 0.08, y - h), (x + w * 0.5, y - h - w * 0.42), (x + w * 1.08, y - h)], fill=col)
    d.rect([x + w * 0.72, y - h - w * 0.36, x + w * 0.82, y - h - w * 0.12], fill=col)    # chimney
    if ruined:
        d.poly([(x + w * 0.3, y - h - w * 0.2), (x + w * 0.55, y - h - w * 0.42), (x + w * 0.6, y - h - w * 0.1)], fill=(0, 0, 0, 0))
    wins = [(0.15, 0.25), (0.6, 0.25), (0.15, 0.62), (0.6, 0.62)]
    for i, (fx, fy) in enumerate(wins):
        wx, wy = x + w * fx, y - h + h * fy * 0.9
        c = (lit[i] if lit and i in lit else (win_col or (20, 20, 26, 255)))
        d.rect([wx, wy, wx + w * 0.25, wy + h * 0.2], fill=c)
        d.line([(wx + w * 0.125, wy), (wx + w * 0.125, wy + h * 0.2)], fill=col, width=max(1, w * 0.015))
        d.line([(wx, wy + h * 0.1), (wx + w * 0.25, wy + h * 0.1)], fill=col, width=max(1, w * 0.015))
    d.rect([x + w * 0.42, y - h * 0.33, x + w * 0.58, y], fill=(6, 6, 8, 255))   # door
    # balcony rail
    d.rect([x - w * 0.02, y - h * 0.5, x + w * 1.02, y - h * 0.47], fill=col)

def well(d, x, y, s, col, rope=True):
    d.rrect([x - 46 * s, y - 52 * s, x + 46 * s, y], 6 * s, fill=col)
    for k in range(4): d.line([(x - 46 * s, y - 13 * s * (k + 1)), (x + 46 * s, y - 13 * s * (k + 1))], fill=tuple(min(255, v + 12) for v in col[:3]) + (255,), width=1.2 * s)
    d.rect([x - 42 * s, y - 132 * s, x - 34 * s, y - 50 * s], fill=col); d.rect([x + 34 * s, y - 132 * s, x + 42 * s, y - 50 * s], fill=col)
    d.poly([(x - 60 * s, y - 128 * s), (x, y - 160 * s), (x + 60 * s, y - 128 * s)], fill=col)
    d.rect([x - 36 * s, y - 112 * s, x + 36 * s, y - 106 * s], fill=col)
    if rope: d.line([(x + 4 * s, y - 108 * s), (x + 4 * s, y - 70 * s)], fill=col, width=1.6 * s); d.rrect([x - 6 * s, y - 72 * s, x + 14 * s, y - 56 * s], 3 * s, fill=col)

def car(d, x, y, s, col, lights=True, facing=1):
    """small hatchback silhouette, rear view-ish side; y = ground"""
    d.rrect([x - 70 * s, y - 52 * s, x + 70 * s, y - 14 * s], 14 * s, fill=col)
    d.poly([(x - 48 * s, y - 50 * s), (x - 30 * s, y - 84 * s), (x + 34 * s, y - 84 * s), (x + 56 * s, y - 50 * s)], fill=col)
    d.ell([x - 58 * s, y - 30 * s, x - 26 * s, y + 2 * s], fill=col); d.ell([x + 26 * s, y - 30 * s, x + 58 * s, y + 2 * s], fill=col)

def crow(d, x, y, s, col):
    d.poly([(x - 14 * s, y - 2 * s), (x - 4 * s, y - 6 * s), (x, y - 1 * s), (x + 4 * s, y - 6 * s), (x + 14 * s, y - 2 * s), (x + 2 * s, y + 1 * s), (x - 2 * s, y + 1 * s)], fill=col)

def caption(im, title, sub=None, y=1700):
    d = D(im)
    lay = new(); ld = D(lay); ld.rrect([60, y - 70, W - 60, y + (70 if sub else 50)], 26, fill=(4, 5, 8, 190)); im.alpha_composite(lay)
    d.text((W / 2, y - 18 if sub else y - 10), title, F('bold', 46), (240, 234, 220, 255))
    if sub: d.text((W / 2, y + 36), sub, F('bold', 30), (200, 170, 110, 255))

# ---------------------------------------------------------------- v2 figures: smooth tapered anatomy
def capsule(d, pts, radii, fill):
    for (x, y), r in zip(pts, radii): d.ell([x - r, y - r, x + r, y + r], fill=fill)
    for (p0, r0), (p1, r1) in zip(zip(pts, radii), zip(pts[1:], radii[1:])):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        d.poly([(p0[0] + nx * r0, p0[1] + ny * r0), (p1[0] + nx * r1, p1[1] + ny * r1), (p1[0] - nx * r1, p1[1] - ny * r1), (p0[0] - nx * r0, p0[1] - ny * r0)], fill=fill)
def spline(pts, n=10, closed=True):
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    out = []
    rng_ = range(len(pts)) if closed else range(len(pts) - 1)
    for i in rng_:
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3] if i + 3 < len(P) else P[-1]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return out

def body_layer(x, y, h, c, kind, opts):
    """kind: man/woman/child/girl. returns RGBA layer + head info. Coordinates in body units (height 100), y up."""
    lay = new(); dc = D(lay); s = h / 100.0
    d = D(new()) if (opts.get('coat_only') or opts.get('hair_only')) else dc
    dco = D(new()) if opts.get('hair_only') else dc
    X = lambda v: x + v * s; Y = lambda v: y - v * s
    child = kind in ('child', 'girl')
    hu = 100 / (5.6 if child else 7.4)          # head height in units
    head_cy = 100 - hu / 2; head_rx = hu * 0.40; head_ry = hu * 0.5
    sh_y = 100 - hu * 1.25; sh_w = (13 if kind == 'man' else 11 if kind == 'woman' else 9.5)
    hip_y = 50 if not child else 47; hip_w = (8.5 if kind == 'man' else 9.5 if kind == 'woman' else 7)
    leg = opts.get('legs', 'stand')
    # legs
    if opts.get('legpose'): lk, lf, rk, rf = opts['legpose']
    elif leg == 'walk': lf, rf, lk, rk = (-9, 1), (7, 0.5), (-4, 25), (5, 26)
    else: lf, rf, lk, rk = (-4.5, 1), (4.5, 1), (-4, 25), (4, 25)
    for side, (kx, ky), (fx, fy) in ((-1, lk, lf), (1, rk, rf)):
        capsule(d, [(X(side * hip_w * 0.5), Y(hip_y)), (X(kx), Y(ky)), (X(fx), Y(fy + 2))], [5.6 * s, 3.8 * s, 2.6 * s], c)
        d.ell([X(fx - 3), Y(fy + 3.5), X(fx + 5 * (1 if side > 0 else 0.6)), Y(fy - 0.5)], fill=c)
    # torso (smooth)
    tor = [(X(-sh_w), Y(sh_y - 1)), (X(-sh_w * 0.6), Y(sh_y + 2.2)), (X(sh_w * 0.6), Y(sh_y + 2.2)), (X(sh_w), Y(sh_y - 1)),
           (X(sh_w * 0.82), Y(sh_y - 14)), (X(hip_w * 0.95), Y(hip_y + 6)), (X(hip_w), Y(hip_y - 2)), (X(-hip_w), Y(hip_y - 2)), (X(-hip_w * 0.95), Y(hip_y + 6)), (X(-sh_w * 0.82), Y(sh_y - 14))]
    d.poly(spline(tor, 8), fill=c)
    coat = opts.get('coat')
    cc = opts.get('coat_col', c)
    if coat == 'long':
        dco.poly(spline([(X(-sh_w * 0.86), Y(sh_y)), (X(sh_w * 0.86), Y(sh_y)), (X(sh_w * 0.8), Y(sh_y - 14)), (X(hip_w * 1.05), Y(hip_y)), (X(hip_w * 1.2), Y(26)), (X(0), Y(25)), (X(-hip_w * 1.2), Y(26)), (X(-hip_w * 1.05), Y(hip_y)), (X(-sh_w * 0.8), Y(sh_y - 14))], 8), fill=cc)
    elif coat in ('raincoat', 'dress'):
        hem = 30 if coat == 'raincoat' else 18
        pts = [(X(-sh_w * 0.85), Y(sh_y)), (X(sh_w * 0.85), Y(sh_y)), (X(hip_w * 1.25), Y(hip_y + 4))]
        n = 7
        for k in range(n + 1):
            t = k / n; px = hip_w * 1.9 - t * hip_w * 3.8; py = hem + (1.6 if k % 2 else -0.6)
            pts.append((X(px), Y(py)))
        pts.append((X(-hip_w * 1.25), Y(hip_y + 4)))
        dco.poly(spline(pts, 6), fill=cc)
    # arms
    def arm(side, pose):
        sx, sy = side * sh_w * 0.92, sh_y - 1.5
        if pose == 'down': e, w_ = (side * (sh_w + 1.5), sh_y - 17), (side * (sh_w + 0.5), sh_y - 32)
        elif pose == 'carry': e, w_ = (side * (sh_w + 1), sh_y - 15), (side * 3, sh_y - 21)
        elif pose == 'raise': e, w_ = (side * (sh_w + 5), sh_y - 9), (side * (sh_w + 4), sh_y + 6)
        elif pose == 'forward': e, w_ = (side * (sh_w + 3), sh_y - 14), (side * (sh_w + 9), sh_y - 20)
        elif pose == 'swing': e, w_ = (side * (sh_w + 1) + 3, sh_y - 16), (side * (sh_w - 1) + 6, sh_y - 30)
        else: e, w_ = pose
        cc_ = cc if coat in ('raincoat', 'long') else c
        capsule(dco if coat in ('raincoat', 'long') else d, [(X(sx), Y(sy)), (X(e[0]), Y(e[1])), (X(w_[0]), Y(w_[1]))], [3.5 * s, 2.8 * s, 2.2 * s], cc_)
        d.ell([X(w_[0]) - 2.6 * s, Y(w_[1]) - 2.6 * s, X(w_[0]) + 2.6 * s, Y(w_[1]) + 3.2 * s], fill=c)
        return (X(w_[0]), Y(w_[1]))
    lh = arm(-1, opts.get('larm', 'down')); rh = arm(1, opts.get('rarm', 'down'))
    if opts.get('box'):
        d.rrect([X(-12), Y(sh_y - 12), X(12), Y(sh_y - 30)], 1.5 * s, fill=c)
    # neck + head
    hx = X(opts.get('head_dx', 0)); hy = Y(head_cy)
    capsule(d, [(X(0), Y(sh_y + 1)), (hx, Y(head_cy - head_ry * 0.6))], [2.6 * s, 2.2 * s], c)
    d.ell([hx - head_rx * s, hy - head_ry * s, hx + head_rx * s, hy + head_ry * s], fill=c)
    hr = head_ry * s; hw = head_rx * s
    dh = dc if opts.get('hair_only') else d
    hair = opts.get('hair')
    if hair == 'bob':
        dh.poly(spline([(hx - hw * 1.18, hy + hr * 0.55), (hx - hw * 1.25, hy - hr * 0.3), (hx - hw * 0.7, hy - hr * 1.12), (hx + hw * 0.7, hy - hr * 1.12), (hx + hw * 1.25, hy - hr * 0.3), (hx + hw * 1.18, hy + hr * 0.55), (hx, hy + hr * 0.45)], 8), fill=c)
    elif hair == 'ponytail':
        dh.ell([hx - hw * 1.06, hy - hr * 1.08, hx + hw * 1.06, hy + hr * 0.2], fill=c)
        capsule(dh, [(hx, hy - hr * 0.2), (hx + hw * 0.2, hy + hr * 0.9), (hx + hw * 0.1, hy + hr * 2.1)], [hw * 0.42, hw * 0.34, hw * 0.12], c)
    elif hair == 'beanie':
        dh.poly(spline([(hx - hw * 1.08, hy - hr * 0.25), (hx - hw * 0.85, hy - hr * 1.05), (hx, hy - hr * 1.3), (hx + hw * 0.85, hy - hr * 1.05), (hx + hw * 1.08, hy - hr * 0.25)], 8, closed=True), fill=c)
    elif hair == 'braid':
        dh.ell([hx - hw * 1.06, hy - hr * 1.06, hx + hw * 1.06, hy + hr * 0.35], fill=c)
        side = opts.get('braid_side', 1)
        bx0, by0 = hx + side * hw * 0.85, hy + hr * 0.2
        pts = [(bx0, by0), (bx0 + side * hw * 0.55, by0 + hr * 1.6), (bx0 + side * hw * 0.3, by0 + hr * 4.0), (bx0 + side * hw * 0.45, by0 + hr * 6.8)]
        pp = spline(pts, 10, closed=False)
        capsule(dh, pp[::2], [hw * (0.30 - 0.12 * k / (len(pp) / 2)) for k in range(len(pp[::2]))], c)
        for k, (px, py) in enumerate(pp):
            if k % 2: continue
            off = (1 if (k // 2) % 2 else -1) * hw * 0.16; rw = hw * (0.30 - 0.11 * k / len(pp))
            dh.ell([px + off - rw, py - rw * 0.75, px + off + rw, py + rw * 0.75], fill=c)
        ex, ey = pp[-1]; dh.poly([(ex - hw * 0.2, ey), (ex + hw * 0.2, ey), (ex + hw * 0.12, ey + hr * 0.5), (ex - hw * 0.12, ey + hr * 0.5)], fill=c)
    if coat == 'raincoat':   # hood bunched behind neck
        dco.ell([hx - hw * 1.3, hy + hr * 0.4, hx + hw * 1.3, hy + hr * 1.3], fill=cc)
    if opts.get('toy'):
        tx, ty = lh; t = 3.4 * s
        d.ell([tx - t, ty, tx + t, ty + t * 2.2], fill=c); d.ell([tx - t * 0.8, ty - t * 1.5, tx + t * 0.8, ty + t * 0.2], fill=c)
        capsule(d, [(tx - t * 0.4, ty - t * 1.2), (tx - t * 0.6, ty - t * 3.2)], [t * 0.28, t * 0.22], c)
        capsule(d, [(tx + t * 0.4, ty - t * 1.2), (tx + t * 1.6, ty - t * 2.0)], [t * 0.28, t * 0.22], c)
    if opts.get('bell'):
        bx, by = rh; b = 2.8 * s
        d.poly([(bx - b, by + b * 2.6), (bx + b, by + b * 2.6), (bx + b * 0.6, by + b * 0.8), (bx - b * 0.6, by + b * 0.8)], fill=opts.get('bell_col', c))
        d.line([(bx, by), (bx, by + b * 0.9)], fill=c, width=0.8 * s)
    return lay, (hx, hy, hw, hr)

def person(im, x, y, h, kind, col=(6, 6, 10), rim=(150, 170, 210), light=(0.5, -0.8), rim_px=None, accent=None, accent_a=140, **opts):
    """smooth silhouette + rim light computed from mask shift toward the light"""
    body, head = body_layer(x, y, h, col + (255,), kind, opts)
    a = np.asarray(body.getchannel('A'), np.float32) / 255
    sh = rim_px or max(2, h * K / 170)
    dx, dy = int(round(-light[0] * sh)), int(round(-light[1] * sh))
    shifted = np.roll(np.roll(a, dy, 0), dx, 1)
    edge = np.clip(a - shifted, 0, 1)
    glowm = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sh * 0.6)), np.float32) / 255
    glowm = np.clip(glowm * 1.6, 0, 1) * a
    im.alpha_composite(body)
    if accent:
        cm, _ = body_layer(x, y, h, (255, 255, 255, 255), kind, {**opts, 'coat_only': True, 'coat_col': (255, 255, 255, 255)})
        m = np.asarray(cm.getchannel('A'), np.float32) / 255
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        lg = np.clip(0.3 + 0.7 * ((xx - x * K) * light[0] - (yy - (y - h * 0.6) * K) * light[1]) / (h * K * 0.3), 0.12, 1)
        arr = np.zeros(a.shape + (4,), np.uint8); arr[..., :3] = accent; arr[..., 3] = (m * lg * accent_a).clip(0, 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(arr, 'RGBA'))
        if opts.get('hair') == 'braid':
            hl, _ = body_layer(x, y, h, col + (255,), kind, {**opts, 'hair_only': True}); im.alpha_composite(hl)
    rl = np.zeros(a.shape + (4,), np.uint8); rl[..., :3] = rim; rl[..., 3] = (glowm * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(rl, 'RGBA'))
    return head

def drape(d, pts, fill, shade, folds, im=None):
    """sheet-covered furniture: smooth outline + soft fold shading"""
    d.poly(spline(pts, 10), fill=fill)
    if im is not None and folds:
        lay = new(); ld = D(lay)
        for f in folds: ld.line(f, fill=shade, width=10)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5 * K)))


def actor(x, y, h, kind, **kw):
    """render a person on a small local canvas; returns (RGBA image at 1x, left, top)"""
    global W, H
    bw, bh = int(h * 0.95) + 20, int(h * 1.18) + 20
    ow, oh = W, H; W, H = bw, bh
    try:
        loc = Image.new('RGBA', (bw * K, bh * K), (0, 0, 0, 0))
        person(loc, bw / 2, h * 1.06 + 10, h, kind, **kw)
    finally:
        W, H = ow, oh
    return loc.resize((bw, bh), Image.LANCZOS), int(x - bw / 2), int(y - (h * 1.06 + 10))
