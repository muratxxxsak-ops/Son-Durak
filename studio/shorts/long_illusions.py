"""Long-form video: 30 OPTICAL ILLUSIONS THAT BREAK YOUR BRAIN (1280x720, 24 fps). LONGFORM.md / GROWTH.md §4 (2nd in series).
Usage: python3 long_illusions.py specs/L003.json [--still] [--jobs 2]
Every illusion is drawn by code here (no stock images, no downloaded pictures). Classic illusions are public scientific
figures; the drawings, wording and narration are our own. Narration: Kokoro (Apache-2.0).
Each illusion: question (voice) -> look (countdown) -> reveal (animation + short explanation) -> next.
"""
import sys, os, json, math, random, subprocess, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import font, mix, clamp01, ease_back, ease_out, ease_in_out, text_sprite, scaled_paste, SFX, music_bed, tts, SR

W, H, FPS = 1280, 720, 24
CX, CY = 640, 352
SY0, SY1 = 66, 638          # stage area
WHITE, BLACK = (255, 255, 255), (0, 0, 0)

def canvas(col):
    return Image.new('RGB', (W, H), col)

def lerpc(a, b, u): return mix(a, b, u)

def dashed(d, p0, p1, col, w=4, dash=14):
    L = math.dist(p0, p1); n = max(1, int(L / dash))
    for k in range(0, n, 2):
        a = k / n; b = min(1, (k + 1) / n)
        d.line((p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a, p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b), fill=col, width=w)

RED = (235, 30, 45)

# ------------------------------------------------------------------ the 30 illusions
def cafe_wall(t, ph, u):
    im = canvas((200, 200, 200)); d = ImageDraw.Draw(im)
    tw, th, x0, y0, rows = 60, 50, 70, 120, 9
    offs = [0, 30, 60, 30]
    k = clamp01((u - 0.45) / 0.4) if ph == 'reveal' else 0
    for r in range(rows):
        off = offs[r % 4] * (1 - ease_in_out(k))
        y = y0 + r * (th + 4)
        for c in range(-2, 22):
            x = x0 + c * tw + off
            col = BLACK if c % 2 == 0 else WHITE
            d.rectangle((max(x0, x), y, min(x0 + 1140, x + tw - 1), y + th - 1), fill=col) if x + tw > x0 and x < x0 + 1140 else None
        d.rectangle((x0, y + th, x0 + 1140, y + th + 3), fill=(128, 128, 128))
    if ph == 'reveal' and u > 0.05:
        for r in range(rows - 1):
            y = y0 + r * (th + 4) + th + 1.5
            d.line((x0, y, x0 + 1140 * clamp01(u / 0.4), y), fill=RED, width=3)
    return im

def ebbinghaus(t, ph, u):
    bg = (245, 245, 240); im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(u) if ph == 'reveal' else 1
    gc = lerpc(bg, (150, 160, 175), f)
    for (cx, R, rr, n) in ((390, 165, 70, 6), (890, 78, 17, 8)):
        for k in range(n):
            a = 2 * math.pi * k / n; x, y = cx + R * math.cos(a), CY + R * math.sin(a)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=gc)
        d.ellipse((cx - 40, CY - 40, cx + 40, CY + 40), fill=(255, 140, 0))
    if ph == 'reveal' and u > 0.3:
        for y in (CY - 40, CY + 40): dashed(d, (300, y), (980, y), RED, 3)
    return im

_sg = None
def scint_grid(t, ph, u):
    global _sg
    if _sg is None:
        im = canvas(BLACK); d = ImageDraw.Draw(im); sp = 64
        for x in range(64, W, sp): d.rectangle((x - 5, SY0, x + 5, SY1), fill=(105, 105, 105))
        for y in range(SY0 + 30, SY1, sp): d.rectangle((0, y - 5, W, y + 5), fill=(105, 105, 105))
        for x in range(64, W, sp):
            for y in range(SY0 + 30, SY1, sp): d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=WHITE)
        _sg = im
    return _sg.copy()

def _top(a, b, P0):
    return [P0, (P0[0] + a[0], P0[1] + a[1]), (P0[0] + a[0] + b[0], P0[1] + a[1] + b[1]), (P0[0] + b[0], P0[1] + b[1])]

def _table(d, pts, leg=95, top=(176, 104, 56), edge=(90, 50, 25)):
    ys = sorted(range(4), key=lambda i: pts[i][1])
    for i in ys[1:]:
        x, y = pts[i]; d.rectangle((x - 5, y, x + 5, y + leg), fill=edge)
    d.polygon(pts, fill=top, outline=edge, width=5)

def shepard(t, ph, u):
    im = canvas((235, 238, 242)); d = ImageDraw.Draw(im)
    a1, b1 = (250, -105), (75, 62)
    rot = lambda v: (-v[1], v[0])
    a2, b2 = rot(a1), rot(b1)
    c1 = (390, 330); c2 = (900, 300)
    def centered(a, b, c):
        P0 = (c[0] - (a[0] + b[0]) / 2, c[1] - (a[1] + b[1]) / 2); return _top(a, b, P0)
    p1 = centered(a1, b1, c1); p2 = centered(a2, b2, c2)
    _table(d, p1); _table(d, p2)
    if ph == 'reveal' and u > 0.05:
        k = ease_in_out(clamp01((u - 0.05) / 0.55)); ang = -math.pi / 2 * k
        ca, sa = math.cos(ang), math.sin(ang)
        cx = c2[0] + (c1[0] - c2[0]) * k; cy = c2[1] + (c1[1] - c2[1]) * k
        q = []
        for (x, y) in p2:
            dx, dy = x - c2[0], y - c2[1]
            q.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
        d.polygon(q, outline=RED, width=6)
    return im

_lilac = {}
def lilac(t, ph, u):
    gap = int(t / 0.1) % 12
    if ph == 'reveal' and u > 0.75: gap = -1
    if gap not in _lilac:
        im = canvas((190, 190, 190)); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for k in range(12):
            if k == gap: continue
            a = 2 * math.pi * k / 12; x, y = CX + 230 * math.cos(a), CY + 230 * math.sin(a)
            od.ellipse((x - 38, y - 38, x + 38, y + 38), fill=(225, 110, 220, 255))
        ov = ov.filter(ImageFilter.GaussianBlur(14)); im.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(im); d.line((CX - 14, CY, CX + 14, CY), fill=BLACK, width=4); d.line((CX, CY - 14, CX, CY + 14), fill=BLACK, width=4)
        _lilac[gap] = im
    return _lilac[gap].copy()

def muller_lyer(t, ph, u):
    bg = (248, 246, 240); im = canvas(bg); d = ImageDraw.Draw(im)
    x0, x1 = 430, 850; f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    fc = lerpc(bg, (20, 20, 30), f)
    for y, s in ((230, 1), (470, -1)):
        d.line((x0, y, x1, y), fill=(20, 20, 30), width=7)
        for (x, sg) in ((x0, 1), (x1, -1)):
            e = 52 * s * sg
            d.line((x, y, x + e, y - 52), fill=fc, width=7); d.line((x, y, x + e, y + 52), fill=fc, width=7)
    if ph == 'reveal' and u > 0.3:
        for x in (x0, x1): dashed(d, (x, 150), (x, 550), RED, 4)
    return im

def squares(t, ph, u):
    k = ease_out(u) if ph == 'reveal' else 0
    im = canvas((0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, SY0, W // 2, SY1), fill=lerpc((40, 40, 46), (150, 150, 150), k))
    d.rectangle((W // 2, SY0, W, SY1), fill=lerpc((222, 222, 228), (150, 150, 150), k))
    for cx in (320, 960): d.rectangle((cx - 90, CY - 90, cx + 90, CY + 90), fill=(128, 128, 128))
    return im

def kanizsa(t, ph, u):
    im = canvas(WHITE); d = ImageDraw.Draw(im)
    R = 230; cy = CY + 25
    rot = 180 * ease_in_out(clamp01(u / 0.6)) if ph == 'reveal' else 0
    for k in range(3):
        a = -90 + 120 * k; x, y = CX + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        th = math.degrees(math.atan2(cy - y, CX - x)) + rot
        d.pieslice((x - 72, y - 72, x + 72, y + 72), th + 30, th + 330, fill=BLACK)
    for k in range(3):
        a = 90 + 120 * k; x, y = CX + R * 0.92 * math.cos(math.radians(a)), cy + R * 0.92 * math.sin(math.radians(a))
        for j in (-1, 1):
            b = math.radians(a + 180 + 30 * j); d.line((x, y, x + 95 * math.cos(b), y + 95 * math.sin(b)), fill=BLACK, width=6)
    return im

def zollner(t, ph, u):
    bg = WHITE; im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    hc = lerpc(bg, BLACK, f)
    for i in range(7):
        ox = -260 + i * 150
        p0 = (ox + 200, SY1 - 10); p1 = (ox + 760, SY0 + 10)
        L = math.dist(p0, p1); ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        for s in np.arange(20, L - 10, 34):
            x, y = p0[0] + ux * s, p0[1] + uy * s
            if i % 2: d.line((x - 26, y, x + 26, y), fill=hc, width=4)
            else: d.line((x, y - 26, x, y + 26), fill=hc, width=4)
        d.line(p0 + p1, fill=BLACK, width=6)
    return im

def _heart(cx, cy, s):
    pts = []
    for k in range(200):
        a = 2 * math.pi * k / 200
        x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    return pts

def afterimage(t, ph, u):
    im = canvas(WHITE); d = ImageDraw.Draw(im)
    if ph != 'reveal':
        d.polygon(_heart(CX, CY + 10, 15), fill=(0, 215, 215))
    d.ellipse((CX - 7, CY - 7, CX + 7, CY + 7), fill=BLACK)
    return im

def ponzo(t, ph, u):
    bg = (240, 236, 228); im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    rc = lerpc(bg, (60, 60, 70), f)
    d.line((380, SY1, CX, SY0 + 20), fill=rc, width=8); d.line((900, SY1, CX, SY0 + 20), fill=rc, width=8)
    for k in range(9):
        y = SY1 - 25 - k * 58; hw = 300 * (y - SY0) / (SY1 - SY0) + 20
        d.line((CX - hw, y, CX + hw, y), fill=lerpc(bg, (150, 120, 90), f), width=5)
    for y in (215, 505): d.rectangle((CX - 110, y - 11, CX + 110, y + 11), fill=(255, 200, 0), outline=(120, 90, 0), width=2)
    if ph == 'reveal' and u > 0.3:
        for x in (CX - 110, CX + 110): dashed(d, (x, 160), (x, 560), RED, 4)
    return im

def hermann(t, ph, u):
    im = canvas(WHITE); d = ImageDraw.Draw(im)
    s, g = 92, 20
    for x in range(26, W, s + g):
        for y in range(SY0 + 4, SY1, s + g): d.rectangle((x, y, x + s, min(y + s, SY1)), fill=BLACK)
    return im

def _arc_shape(cx, cy, R1, R2, a0=55, a1=125):
    pts = [(cx + R1 * math.cos(math.radians(a)), cy - R1 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 60)]
    pts += [(cx + R2 * math.cos(math.radians(a)), cy - R2 * math.sin(math.radians(a))) for a in np.linspace(a1, a0, 60)]
    return pts

def jastrow(t, ph, u):
    im = canvas((246, 244, 238)); d = ImageDraw.Draw(im)
    R1, R2 = 330, 230; cyA = 540; dy = 175
    k = ease_in_out(clamp01((u - 0.05) / 0.5)) if ph == 'reveal' else 0
    d.polygon(_arc_shape(CX, cyA + dy, R1, R2), fill=(40, 110, 235))
    d.polygon(_arc_shape(CX, cyA + dy * k, R1, R2), fill=(235, 60, 60) if k < 1 else (235, 60, 60))
    if k >= 1: d.polygon(_arc_shape(CX, cyA + dy, R1, R2), outline=WHITE, width=3)
    return im

_stripes = None
def stepping(t, ph, u):
    global _stripes
    if _stripes is None:
        im = canvas(WHITE); d = ImageDraw.Draw(im)
        for x in range(0, W, 32): d.rectangle((x, SY0, x + 15, SY1), fill=BLACK)
        _stripes = im
    f = ease_out(clamp01(u / 0.5)) if ph == 'reveal' else 0
    im = Image.blend(_stripes, canvas((128, 128, 128)), f) if f > 0 else _stripes.copy()
    d = ImageDraw.Draw(im)
    period = 16.0; ph_ = (t % period) / period; x = 80 + (1100 - 160) * (1 - abs(1 - 2 * ph_))
    d.rectangle((x, 255, x + 160, 295), fill=(255, 235, 0)); d.rectangle((x, 410, x + 160, 450), fill=(15, 25, 110))
    return im

def hering(t, ph, u):
    bg = WHITE; im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    rc = lerpc(bg, (30, 30, 40), f)
    for k in range(48):
        a = math.pi * k / 48; dx, dy = math.cos(a) * 900, math.sin(a) * 900
        d.line((CX - dx, CY - dy, CX + dx, CY + dy), fill=rc, width=2)
    for x in (510, 770): d.line((x, SY0, x, SY1), fill=RED, width=7)
    return im

def necker(t, ph, u):
    im = canvas((245, 245, 250)); d = ImageDraw.Draw(im)
    s = 250; o = (110, -85); a = (CX - s / 2 - o[0] / 2, CY - s / 2 - o[1] / 2)
    F = [(a[0], a[1]), (a[0] + s, a[1]), (a[0] + s, a[1] + s), (a[0], a[1] + s)]
    B = [(x + o[0], y + o[1]) for x, y in F]
    if ph == 'reveal' and u > 0.15:
        face = F if int((u - 0.15) * 6) % 2 == 0 else B
        d.polygon(face, fill=(120, 190, 255))
    for P in (F, B): d.polygon(P, outline=(20, 20, 40), width=6)
    for p, q in zip(F, B): d.line(p + q, fill=(20, 20, 40), width=6)
    return im

def whites(t, ph, u):
    f = ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 0
    im = canvas((150, 150, 150)); d = ImageDraw.Draw(im)
    y0, sh, n = 150, 34, 13
    for r in range(n):
        col = BLACK if r % 2 else WHITE
        d.rectangle((180, y0 + r * sh, 1100, y0 + (r + 1) * sh - 1), fill=lerpc(col, (150, 150, 150), f))
    for r in range(n):
        if 2 <= r <= n - 3:
            x = 330 if r % 2 else 810
            d.rectangle((x, y0 + r * sh, x + 140, y0 + (r + 1) * sh - 1), fill=(128, 128, 128))
    return im

def delboeuf(t, ph, u):
    bg = (250, 250, 250); im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    rc = lerpc(bg, (30, 30, 30), f)
    for (cx, rr) in ((400, 62), (880, 150)):
        d.ellipse((cx - rr, CY - rr, cx + rr, CY + rr), outline=rc, width=5)
        d.ellipse((cx - 46, CY - 46, cx + 46, CY + 46), fill=(25, 25, 35))
    if ph == 'reveal' and u > 0.3:
        for y in (CY - 46, CY + 46): dashed(d, (300, y), (1000, y), RED, 3)
    return im

_trox = None
def troxler(t, ph, u):
    global _trox
    if _trox is None:
        im = canvas((175, 175, 175)); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        cols = [(255, 150, 160), (150, 200, 255), (170, 240, 160), (255, 220, 130), (210, 160, 255), (130, 230, 230)]
        for k, c in enumerate(cols):
            a = 2 * math.pi * k / 6 + 0.3; x, y = CX + 360 * math.cos(a), CY + 200 * math.sin(a)
            od.ellipse((x - 110, y - 110, x + 110, y + 110), fill=c + (255,))
        ov = ov.filter(ImageFilter.GaussianBlur(45)); im.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(im); d.line((CX - 14, CY, CX + 14, CY), fill=BLACK, width=4); d.line((CX, CY - 14, CX, CY + 14), fill=BLACK, width=4)
        _trox = im
    return _trox.copy()

_spiral = None; _still = None
def mae(t, ph, u):
    global _spiral, _still
    if _spiral is None:
        S = 560; yy, xx = np.mgrid[0:S, 0:S] - S / 2; r = np.hypot(xx, yy) + 1e-6; a = np.arctan2(yy, xx)
        v = np.sin(4 * a + 6.0 * np.log(r)) > 0
        img = np.where(v, 245, 20).astype(np.uint8); img[r > S / 2 - 4] = 0
        rgb = np.stack([img] * 3, -1); _spiral = Image.fromarray(rgb)
        mask = Image.fromarray(((r <= S / 2 - 4) * 255).astype(np.uint8)); _spiral.putalpha(mask)
        rr = random.Random(5); st = canvas((60, 80, 60)); sd = ImageDraw.Draw(st)
        for k in range(900):
            x, y = rr.uniform(0, W), rr.uniform(SY0, SY1); s = rr.uniform(4, 16)
            sd.ellipse((x - s, y - s, x + s, y + s), fill=(rr.randint(90, 230), rr.randint(120, 240), rr.randint(60, 140)))
        _still = st
    if ph == 'reveal':
        im = _still.copy(); d = ImageDraw.Draw(im); d.ellipse((CX - 7, CY - 7, CX + 7, CY + 7), fill=RED); return im
    im = canvas((15, 15, 25)); sp = _spiral.rotate(-t * 140, resample=Image.BILINEAR)
    im.paste(sp, (CX - 280, CY - 280), sp); d = ImageDraw.Draw(im); d.ellipse((CX - 7, CY - 7, CX + 7, CY + 7), fill=RED)
    return im

def vert_horiz(t, ph, u):
    im = canvas((245, 245, 245)); d = ImageDraw.Draw(im)
    L = 340; y = 520
    d.line((CX - L / 2, y, CX + L / 2, y), fill=(20, 20, 30), width=8); d.line((CX, y, CX, y - L), fill=(20, 20, 30), width=8)
    if ph == 'reveal' and u > 0.05:
        k = ease_in_out(clamp01((u - 0.05) / 0.5)); a = -math.pi / 2 * (1 - k)
        px, py = CX - L / 2 * k, y + 40 * k
        d.line((px, py, px + L * math.cos(a), py + L * math.sin(a)), fill=RED, width=8)
    return im

def sander(t, ph, u):
    bg = (250, 248, 242); im = canvas(bg); d = ImageDraw.Draw(im)
    f = 1 - ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 1
    ec = lerpc(bg, (30, 30, 40), f)
    A, B, C, D, E, F = (160, 490), (720, 490), (850, 230), (290, 230), (1020, 490), (1150, 230)
    d.polygon([A, B, C, D], outline=ec, width=6); d.polygon([B, E, F, C], outline=ec, width=6)
    d.line(D + B, fill=RED, width=7); d.line(B + F, fill=RED, width=7)
    if ph == 'reveal' and u > 0.3:
        L1, L2 = math.dist(D, B), math.dist(B, F)
        for (p, q, L) in ((D, B, L1), (B, F, L2)):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 40)
            d.text(m, f'{L:.0f} px', font=font('archivo', 34), fill=RED, anchor='mm', stroke_width=4, stroke_fill=WHITE)
    return im

def mach(t, ph, u):
    im = canvas((235, 235, 235)); d = ImageDraw.Draw(im)
    n = 8; x0, x1 = 140, 1140; w = (x1 - x0) / n; vals = [int(40 + k * (190 / (n - 1))) for k in range(n)]
    y0, y1 = 110, 400 if ph == 'reveal' else 580
    for k, v in enumerate(vals): d.rectangle((x0 + k * w, y0, x0 + (k + 1) * w, y1), fill=(v, v, v))
    if ph == 'reveal':
        k_ = clamp01(u / 0.5); pts = []
        for k, v in enumerate(vals):
            yy = 610 - (v - 30) * 0.75; pts += [(x0 + k * w, yy), (x0 + (k + 1) * w, yy)]
        m = max(2, int(len(pts) * k_)); d.line(pts[:m], fill=RED, width=5)
        d.text((x0, 425), 'REAL BRIGHTNESS', font=font('archivo', 26), fill=(60, 60, 60), anchor='lm')
    return im

_ouchi = None
def ouchi(t, ph, u):
    global _ouchi
    if _ouchi is None:
        yy, xx = np.mgrid[0:H, 0:W]
        a = ((xx // 44) + (yy // 11)) % 2; b = ((xx // 11) + (yy // 44)) % 2
        inside = np.hypot(xx - CX, yy - CY) < 170
        v = np.where(inside, b, a) * 255
        _ouchi = Image.fromarray(np.stack([v.astype(np.uint8)] * 3, -1))
    return _ouchi.copy()

def poggendorff(t, ph, u):
    bg = WHITE; im = canvas(bg); d = ImageDraw.Draw(im)
    m = -0.45; f = lambda x: 560 + m * (x - 200)
    d.line((200, f(200), 560, f(560)), fill=BLACK, width=6)
    d.line((720, f(720), 1080, f(1080)), fill=(20, 90, 220), width=6)
    d.line((720, f(720) + 48, 1080, f(1080) + 48), fill=(220, 40, 40), width=6)
    d.text((1105, f(1080)), 'A', font=font('archivo', 40), fill=(20, 90, 220), anchor='lm')
    d.text((1105, f(1080) + 48), 'B', font=font('archivo', 40), fill=(220, 40, 40), anchor='lm')
    k = ease_out(clamp01(u / 0.5)) if ph == 'reveal' else 0
    if k < 1:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((560, 110, 720, 600), fill=(150, 150, 160, int(255 * (1 - k))))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
    if ph == 'reveal' and u > 0.45: dashed(d, (560, f(560)), (720, f(720)), BLACK, 6, 12)
    return im

def rubin(t, ph, u):
    im = canvas(WHITE); d = ImageDraw.Draw(im)
    ys = np.array([90, 150, 200, 250, 280, 300, 325, 345, 360, 378, 395, 420, 450, 500, 560, 620])
    xs = np.array([548, 545, 553, 560, 585, 612, 590, 597, 584, 598, 588, 578, 552, 540, 540, 540])
    yy = np.arange(SY0, SY1 + 1); xx = np.interp(yy, ys, xs)
    xx = np.convolve(np.pad(xx, 12, mode='edge'), np.ones(25) / 25, mode='valid')
    left = [(0, SY0)] + list(zip(xx, yy)) + [(0, SY1)]
    right = [(W, SY0)] + [(W - x, y) for x, y in zip(xx, yy)] + [(W, SY1)]
    col = (25, 25, 40)
    if ph == 'reveal':
        sw = int((u - 0.1) * 5) % 2 if u > 0.1 else 0
        if sw: im = canvas((240, 190, 60)); d = ImageDraw.Draw(im); col = (25, 25, 40)
    d.polygon(left, fill=col); d.polygon(right, fill=col)
    return im

def cornsweet(t, ph, u):
    im = canvas((30, 30, 30)); arr = np.zeros((H, W, 3), np.uint8); arr[:] = 30
    xs = np.arange(W); v = np.full(W, 140.0)
    l = (xs >= 560) & (xs < 640); v[l] = 140 - 45 * (xs[l] - 560) / 80
    r = (xs >= 640) & (xs < 720); v[r] = 185 - 45 * (xs[r] - 640) / 80
    v[(xs < 140) | (xs >= 1140)] = 30
    arr[130:580, :, :] = v[None, :, None].astype(np.uint8)
    im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    if ph == 'reveal':
        k = ease_out(clamp01(u / 0.4)); hw = 85 * k
        d.rectangle((CX - hw, 110, CX + hw, 600), fill=(20, 20, 20))
    return im

_mib = None
def mib(t, ph, u):
    global _mib
    if _mib is None:
        S = 760; g = Image.new('RGBA', (S, S), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for x in range(20, S, 62):
            for y in range(20, S, 62):
                if math.hypot(x - S / 2, y - S / 2) < S / 2 - 30:
                    gd.line((x - 9, y, x + 9, y), fill=(40, 80, 255), width=5); gd.line((x, y - 9, x, y + 9), fill=(40, 80, 255), width=5)
        _mib = g
    im = canvas(BLACK); sp = _mib.rotate(t * 40, resample=Image.BILINEAR); im.paste(sp, (CX - 380, CY - 380), sp)
    d = ImageDraw.Draw(im)
    for (x, y) in ((CX - 150, CY - 120), (CX + 160, CY - 90), (CX, CY + 170)):
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 230, 0))
    d.ellipse((CX - 6, CY - 6, CX + 6, CY + 6), fill=(0, 230, 80))
    return im

def bezold(t, ph, u):
    f = ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 0
    im = canvas((150, 150, 150)); d = ImageDraw.Draw(im)
    for (x0, line_c) in ((150, BLACK), (690, WHITE)):
        for k in range(30):
            y = 115 + k * 16
            d.rectangle((x0, y, x0 + 440, y + 7), fill=(205, 40, 40))
            d.rectangle((x0, y + 8, x0 + 440, y + 15), fill=lerpc(line_c, (150, 150, 150), f))
    return im

def sim_gradient(t, ph, u):
    k = ease_out(clamp01(u / 0.6)) if ph == 'reveal' else 0
    g = np.linspace(25, 235, W); arr = np.zeros((H, W, 3), np.float32)
    arr[:] = (g * (1 - k) + 128 * k)[None, :, None]
    arr[:SY0] = 0; arr[SY1:] = 0
    arr[CY - 40:CY + 40, 120:1160] = 128
    return Image.fromarray(arr.astype(np.uint8))

ILL = {f.__name__: f for f in [cafe_wall, ebbinghaus, scint_grid, shepard, lilac, muller_lyer, squares, kanizsa, zollner, afterimage,
                                ponzo, hermann, jastrow, stepping, hering, necker, whites, delboeuf, troxler, mae, vert_horiz, sander,
                                mach, ouchi, poggendorff, rubin, cornsweet, mib, bezold, sim_gradient]}
ANIM = {'lilac', 'stepping', 'mae', 'mib'}

# ------------------------------------------------------------------ HUD
def hud(im, seg, t, B):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, SY0 - 4), fill=(14, 12, 24)); d.rectangle((0, SY1, W, H), fill=(14, 12, 24))
    if seg['type'] == 'ill':
        n = seg['n']
        d.text((26, 31), f'ILLUSION {n}/30', font=font('anton', 36), fill=(255, 214, 10), anchor='lm')
        d.text((240, 31), seg['title'].upper(), font=font('archivo', 26), fill=WHITE, anchor='lm')
        x0 = 860; ww = 390; d.rounded_rectangle((x0, 24, x0 + ww, 38), radius=7, fill=(60, 55, 80))
        d.rounded_rectangle((x0, 24, x0 + ww * n / 30, 38), radius=7, fill=(255, 214, 10))
        if t < seg['t_rev'] + seg.get('delay', 0):
            txt = seg['q']; col = WHITE
        else:
            txt = seg['ans']; col = (120, 255, 160)
        sz = 40 if len(txt) < 44 else (34 if len(txt) < 56 else 29)
        d.text((W / 2, (SY1 + H) / 2), txt, font=font('archivo', sz), fill=col, anchor='mm')
        if seg['t_look'] <= t < seg['t_rev']:
            rem = seg['t_rev'] - t; frac = rem / (seg['t_rev'] - seg['t_look'])
            cx, cy, r = W - 70, SY0 + 62, 40
            d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=(14, 12, 24))
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=(255, 214, 10), width=9)
            d.text((cx, cy), str(int(math.ceil(rem))), font=font('anton', 40), fill=WHITE, anchor='mm')
            if seg.get('stare'):
                d.text((W / 2, SY0 + 26), 'KEEP STARING · DON\'T MOVE YOUR EYES', font=font('archivo', 24), fill=(255, 214, 10), anchor='mm', stroke_width=4, stroke_fill=BLACK)
        if seg.get('delay') and seg['t_rev'] <= t < seg['t_rev'] + seg['delay']:
            d.text((W / 2, SY0 + 26), 'KEEP LOOKING AT THE DOT', font=font('archivo', 26), fill=RED, anchor='mm', stroke_width=4, stroke_fill=WHITE)
    else:
        d.text((26, 31), 'NEURON SNACK', font=font('anton', 34), fill=(255, 214, 10), anchor='lm')
    return im

def mascot_corner(im, t):
    import engine
    m = engine.mascot(80, (t % 3.2) < 0.12)
    im.paste(m, (W - 92, H - 88 + int(3 * math.sin(t * 2.4))), m)

def title_card(t, sub=None):
    im = cafe_wall(0, 'look', 0).filter(ImageFilter.GaussianBlur(1))
    ov = Image.new('RGBA', (W, H), (10, 8, 24, 175)); im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    a = ease_back(min(1, t / 0.6)) if t < 0.6 else 1.0
    scaled_paste(im, text_sprite('30 OPTICAL ILLUSIONS', 'anton', 118, (255, 214, 10), 8, BLACK), W / 2, 250, max(0.01, a), maxw=None)
    scaled_paste(im, text_sprite('THAT BREAK YOUR BRAIN', 'anton', 96, WHITE, 8, BLACK), W / 2, 380, max(0.01, a), maxw=None)
    if sub:
        d = ImageDraw.Draw(im); d.text((W / 2, 500), sub, font=font('archivo', 38), fill=(120, 255, 160), anchor='mm', stroke_width=4, stroke_fill=BLACK)
    return im

def sub_card(im, t0, t):
    from formats.common import sub_card as sc
    dt = t - t0
    if 0 <= dt < 5:
        a = ease_back(dt / 0.35) if dt < 4.6 else clamp01((5 - dt) / 0.4)
        scaled_paste(im, sc('SUBSCRIBE', 'New illusion videos every week'), W / 2, 560, max(0.01, a) * 0.85, maxw=None)

def frame(seg, t, B):
    if seg['type'] == 'ill':
        name = seg['fn']; fn = ILL[name]
        if t < seg['t_rev']: ph, u, tt = 'look', 0.0, t
        else:
            ph = 'reveal'; tt = t; dl = seg.get('delay', 0)
            u = clamp01((t - seg['t_rev'] - dl) / max(1.0, seg['end'] - seg['t_rev'] - dl - 0.8)) if t >= seg['t_rev'] + dl else 0.0
        if name in ANIM: im = fn(tt, ph, u)
        else:
            key = (name, ph, round(u, 2))
            if key not in B['cache']:
                if len(B['cache']) > 300: B['cache'].clear()
                B['cache'][key] = fn(tt, ph, u)
            im = B['cache'][key].copy()
    elif seg['type'] == 'title':
        im = title_card(t, 'Count how many fool you!')
    elif seg['type'] == 'check':
        im = title_card(5, None); d = ImageDraw.Draw(im)
        d.rectangle((0, 170, W, 450), fill=(14, 12, 24))
        d.text((W / 2, 250), seg['big'], font=font('anton', 92), fill=(255, 214, 10), anchor='mm')
        d.text((W / 2, 360), seg['small'], font=font('archivo', 40), fill=WHITE, anchor='mm')
        sub_card(im, 1.5, t)
    else:
        im = title_card(5, None); d = ImageDraw.Draw(im)
        d.rectangle((0, 170, W, 450), fill=(14, 12, 24))
        d.text((W / 2, 250), 'YOUR SCORE: ?/30', font=font('anton', 100), fill=(255, 214, 10), anchor='mm')
        d.text((W / 2, 360), 'Comment it below 👇'.replace(' 👇', '') + ' · Which one got you?', font=font('archivo', 38), fill=WHITE, anchor='mm')
        sub_card(im, 2.0, t)
    im = hud(im, seg, t, B)
    mascot_corner(im, t + seg['start'])
    return im

# ------------------------------------------------------------------ timeline
def build(spec):
    B = dict(cache={}); segs = []; voice = spec['voice']; rate = spec.get('rate', '+0%')
    clips = []; sfx = []; T = 0.0; chapters = []
    def say(txt, t0):
        y, _ = tts(txt, voice, rate); clips.append((t0, y)); return len(y) / SR
    # intro
    d = say(spec['intro_say'], T + 1.0); seg = dict(type='title', start=T, end=T + max(8, d + 2.0)); segs.append(seg)
    chapters.append((T, 'Intro: keep score')); T = seg['end']
    for i, it in enumerate(spec['illusions']):
        n = i + 1; st = T
        chapters.append((st, f"{n}. {it['title']}"))
        sfx.append((st + 0.05, 'whoosh', 0.5))
        dq = say(it['say_q'], st + 0.5)
        t_look = st + 0.5 + dq + 0.3; t_rev = t_look + it.get('look', 6)
        for k in range(1, 4): sfx.append((t_rev - k, 'tick', 0.6))
        sfx.append((t_rev, 'ding', 0.7)); sfx.append((t_rev + 0.02, 'crunch', 0.6))
        dl = it.get('delay', 0)
        dr = say(it['say_r'], t_rev + dl + 0.4)
        end = t_rev + dl + 0.4 + dr + 1.2
        segs.append(dict(type='ill', n=n, fn=it['fn'], title=it['title'], q=it['q'], ans=it['ans'], start=st, end=end,
                         t_look=t_look - st, t_rev=t_rev - st, delay=dl, stare=it.get('stare', False)))
        T = end
        if n in (10, 20):
            d = say(spec['check_say'].format(n=n), T + 0.5)
            segs.append(dict(type='check', big=f'SCORE CHECK: ?/{n}', small='How many fooled you so far? Comment!', start=T, end=T + d + 1.8))
            sfx.append((T + 0.05, 'reveal', 0.6)); T = segs[-1]['end']
    d = say(spec['outro_say'], T + 0.5); segs.append(dict(type='outro', start=T, end=T + d + 3.0)); chapters.append((T, 'Your score')); T = segs[-1]['end']
    return B, segs, clips, sfx, T, chapters

def seg_for(segs, t):
    for s in segs:
        if s['start'] <= t < s['end']: return s
    return segs[-1]

def render_chunk(args):
    spec_path, f0, f1, out = args
    spec = json.load(open(spec_path)); B, segs, _, _, total, _ = build(spec)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f / FPS; s = seg_for(segs, t)
        p.stdin.write(frame(s, t - s['start'], B).tobytes())
    p.stdin.close(); p.wait(); return out

def ts(sec):
    sec = int(sec); return f'{sec // 60:02d}:{sec % 60:02d}'

def main():
    a = sys.argv[1:]; spec_path = a[0]; spec = json.load(open(spec_path))
    B, segs, clips, sfx, total, chapters = build(spec)
    print(f"{spec['id']} total {total:.1f}s ({total / 60:.1f} min), {len(segs)} segments")
    if '--still' in a:
        os.makedirs('/tmp/cs', exist_ok=True); ims = []
        for s in segs:
            if s['type'] != 'ill': continue
            for tt in (s['t_look'] + 0.5, s['t_rev'] + s.get('delay', 0) + (s['end'] - s['start'] - s['t_rev']) * 0.75):
                ims.append(frame(s, tt, B).resize((320, 180)))
        ims.insert(0, frame(segs[0], 3, B).resize((320, 180)))
        cols = 8; rows = math.ceil(len(ims) / cols); sheet = Image.new('RGB', (320 * cols, 180 * rows))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 320, (i // cols) * 180))
        sheet.save(f"/tmp/cs/{spec['id']}.jpg", quality=80); print('still ->', f"/tmp/cs/{spec['id']}.jpg"); return
    # audio
    n = int(total * SR) + SR; voice = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    for off, y in clips:
        s = int(off * SR); voice[s:s + len(y)] += y[:n - s]
    for (t, name, g) in sfx:
        y = SFX(name) * g; s = int(t * SR)
        if 0 <= s < n: fx[s:s + len(y)] += y[:n - s]
    bed = music_bed('mystery', n / SR, spec.get('seed', 1)) * 0.45; bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same'); duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
    m = np.tanh((voice + fx + bed * duck) * 1.5) / 1.5; m = m[:int(total * SR)]
    wav = f"/tmp/{spec['id']}.wav"
    with wave.open(wav, 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes())
    nf = int(total * FPS); jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    k = 8; bounds = [nf * i // k for i in range(k + 1)]
    parts = [(spec_path, bounds[i], bounds[i + 1], f"/tmp/{spec['id']}_p{i}.mp4") for i in range(k)]
    with Pool(jobs) as pool: outs = pool.map(render_chunk, parts)
    lst = f"/tmp/{spec['id']}_list.txt"; open(lst, 'w').write(''.join(f"file '{o}'\n" for o in outs))
    dst = os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}.mp4")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', dst], check=True)
    # thumbnail
    th = title_card(5, None)
    th.save(os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}_thumb.png"))
    json.dump(dict(total=total, chapters=[f'{ts(t)} {name}' for t, name in chapters]), open(f"/tmp/{spec['id']}_meta.json", 'w'), indent=1)
    print('done', dst, f'{os.path.getsize(dst) / 1e6:.1f} MB')

if __name__ == '__main__':
    main()
