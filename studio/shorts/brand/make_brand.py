"""Neuron Snack brand kit: python3 brand/make_brand.py  (run inside studio/shorts)"""
import math, sys, random, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import font, gradient
OUT = os.path.dirname(os.path.abspath(__file__))
CY = (0, 229, 255); PK = (255, 64, 129); OR = (255, 159, 28); YL = (255, 214, 10); BG1 = (14, 10, 40); BG2 = (52, 14, 80)

def neuron(S, bg=True, seed=4):
    r = random.Random(seed)
    im = gradient(BG1, BG2, S, S, angle=35) if bg else Image.new('RGB', (S, S))
    d = ImageDraw.Draw(im); glow = Image.new('RGB', (S, S)); g = ImageDraw.Draw(glow)
    cx, cy, R = S * 0.5, S * 0.52, S * 0.2
    def branch(x, y, a, L, w, depth):
        if depth == 0 or L < S * 0.02: return
        x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L
        d.line((x, y, x2, y2), fill=CY, width=max(2, int(w))); g.line((x, y, x2, y2), fill=CY, width=max(4, int(w * 2.4)))
        d.ellipse((x2 - w * 0.5, y2 - w * 0.5, x2 + w * 0.5, y2 + w * 0.5), fill=CY)
        for s in (-1, 1): branch(x2, y2, a + s * r.uniform(0.35, 0.6), L * 0.68, w * 0.66, depth - 1)
    for k in range(7):
        a = k / 7 * 2 * math.pi + 0.3
        branch(cx + math.cos(a) * R * 0.9, cy + math.sin(a) * R * 0.9, a, S * 0.13, S * 0.028, 3)
    body = Image.new('L', (S, S)); bd = ImageDraw.Draw(body)
    bd.ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    for (bx, by, br) in [(cx + R * 0.82, cy - R * 0.7, R * 0.34), (cx + R * 1.0, cy - R * 0.22, R * 0.28), (cx + R * 0.45, cy - R * 1.0, R * 0.26)]:
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=0)
    col = gradient(OR, PK, S, S, angle=45); im.paste(col, (0, 0), body)
    gl = Image.new('RGB', (S, S)); gl.paste(col, (0, 0), body); glow = ImageChops.add(glow, gl)
    d = ImageDraw.Draw(im)
    for (px, py, pr) in [(-0.4, 0.3, 0.12), (0.2, 0.45, 0.1), (-0.5, -0.25, 0.09), (0.05, -0.05, 0.14), (-0.1, -0.55, 0.08)]:
        x, y, rr = cx + px * R, cy + py * R, pr * R
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=YL)
    glow = glow.filter(ImageFilter.GaussianBlur(S * 0.025))
    return ImageChops.add(im, glow.point(lambda v: int(v * 0.55)))

if __name__ == '__main__':
    av = neuron(1600).resize((800, 800), Image.LANCZOS); av.save(f'{OUT}/avatar_800.png')
    neuron(600).resize((150, 150), Image.LANCZOS).save(f'{OUT}/watermark_150.png')
    W, H = 2560, 1440; b = gradient(BG1, BG2, W, H, angle=60); d = ImageDraw.Draw(b)
    r = random.Random(9)
    for _ in range(240):
        x, y = r.uniform(0, W), r.uniform(0, H); s = r.uniform(1, 4); d.ellipse((x - s, y - s, x + s, y + s), fill=(210, 200, 255))
    nodes = [(r.uniform(0, W), r.uniform(0, H)) for _ in range(70)]
    for i, a in enumerate(nodes):
        for j in range(i + 1, len(nodes)):
            if math.dist(a, nodes[j]) < 260: d.line((a, nodes[j]), fill=(70, 60, 130), width=3)
    for x, y in nodes: d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=CY if r.random() < 0.5 else PK)
    # dark plate behind the safe area so lines don't cross the text
    plate = Image.new('L', (W, H)); ImageDraw.Draw(plate).rounded_rectangle((W / 2 - 790, H / 2 - 215, W / 2 + 790, H / 2 + 215), radius=60, fill=150)
    plate = plate.filter(ImageFilter.GaussianBlur(40)); b.paste(Image.new('RGB', (W, H), BG1), (0, 0), plate); d = ImageDraw.Draw(b)
    lg = neuron(700, bg=False).resize((380, 380), Image.LANCZOS); m = lg.convert('L').point(lambda v: 255 if v > 10 else 0).filter(ImageFilter.GaussianBlur(2))
    x0 = int(W / 2 - 773); b.paste(lg, (x0 - 10, int(H / 2 - 195)), m); d = ImageDraw.Draw(b)
    tx = x0 + 380
    d.text((tx, H / 2 - 45), 'NEURON SNACK', font=font('anton', 180), fill=(255, 255, 255), anchor='lm')
    d.text((tx + 6, H / 2 + 95), 'Bite-size brain games · Quizzes · Illusions', font=font('archivo', 44), fill=CY, anchor='lm')
    d.text((tx + 6, H / 2 + 160), 'NEW SHORTS EVERY DAY', font=font('anton', 56), fill=YL, anchor='lm')
    b.save(f'{OUT}/banner_2560x1440.png')
    pv = b.copy(); dd = ImageDraw.Draw(pv); dd.rectangle((W / 2 - 773, H / 2 - 212, W / 2 + 773, H / 2 + 211), outline=(255, 0, 0), width=6)
    a = av.resize((300, 300)); mk = Image.new('L', (300, 300)); ImageDraw.Draw(mk).ellipse((0, 0, 300, 300), fill=255)
    s = pv.resize((1280, 720)); s.paste(a, (20, 400), mk); s.save('/tmp/cs/banner_preview.jpg')
