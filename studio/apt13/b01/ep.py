"""Apartman 13 · 1. Bölüm – render. python3 ep.py still t.. | part k n | mix"""
import sys, os, math, json, subprocess, wave, random
sys.path.insert(0, '/home/claude/apt13'); sys.path.insert(0, '/home/claude/sondurak/koy')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art
D0 = '/home/claude/apt13/b01'; BG = '/home/claude/apt13/bg'; W, H, FPS, SR = 1080, 1920, 30, 48000
TL = json.load(open(f'{D0}/timeline.json')); L = TL['lines']; TOTAL = TL['total']
def S(i): return L[i]['start']
def E(i): return L[i]['end']
G = '/usr/share/fonts/truetype/google-fonts/ofl/'
def F(k, s): return ImageFont.truetype({'title': G + 'archivoblack/ArchivoBlack-Regular.ttf', 'bold': G + 'firasans/FiraSans-Bold.ttf', 'serif': G + 'gelasio/Gelasio-Italic[wght].ttf'}[k], s)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
_bg = {}
def bg(n):
    if n not in _bg: _bg[n] = Image.open(f'{BG}/{n}.png').convert('RGBA')
    return _bg[n]
CACHE = {}
def spr(kind, h, **kw):
    key = (kind, h, repr(sorted(kw.items())))
    if key not in CACHE: CACHE[key] = art.actor(0, 0, h, kind, **kw)
    return CACHE[key]
def put(base, s, x, y, scale=1.0, alpha=1.0):
    img, l, t = s
    if scale != 1.0: img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
    if alpha < 1: img = img.copy(); img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    base.alpha_composite(img, (int(x + l * scale), int(y + t * scale)))
SHW = {'man': 13, 'woman': 11, 'child': 9.5}
def walk_pose(kind, ph):
    legs = []
    for side, p in ((-1, ph), (1, ph + math.pi)):
        lift = max(0, math.sin(p)) * 5; legs += [(side * 4 + side * 0.5 * lift / 5, 25 + lift * 0.7), (side * 4.5, 1 + lift)]
    o = dict(legpose=tuple(legs)); sw = SHW[kind]; sy = 100 - (100 / (5.6 if kind == 'child' else 7.4)) * 1.25
    for side, p, key in ((-1, ph + math.pi, 'larm'), (1, ph, 'rarm')):
        k = math.sin(p); o[key] = ((side * (sw + 1.5), sy - 17 + k * 1.5), (side * (sw + 0.5) + k, sy - 32 + k * 4))
    return o
def walker(base, kind, h, x, y, ph, scale=1.0, **kw):
    q = int((ph / (2 * math.pi)) * 8) % 8; put(base, spr(kind, h, **walk_pose(kind, q / 8 * 2 * math.pi), **kw), x, y, scale)
WARM = (255, 200, 150); COLD = (170, 190, 220)
KEREM = dict(rim=WARM, light=(0.6, -0.8), col=(18, 16, 18))
ELIF = dict(rim=WARM, light=(-0.6, -0.8), col=(20, 14, 16), hair='bob', coat='dress', coat_col=(60, 34, 40, 255))
DENIZ = dict(rim=WARM, light=(-0.6, -0.8), col=(16, 14, 20), hair='bob', coat='long', coat_col=(40, 40, 60, 255))
ALI = dict(rim=WARM, light=(0.5, -0.8), col=(16, 14, 18))
def talk(i): return 1 if any(L[k]['start'] - 0.05 < T_NOW < L[k]['end'] for k in i) else 0
T_NOW = 0.0

def cam(img, fx, fy, z):
    cw, ch = W / z, H / z; x0 = min(max(fx - cw / 2, 0), W - cw); y0 = min(max(fy - ch / 2, 0), H - ch)
    return cv2.warpAffine(img, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
_r = np.random.default_rng(3); ASH = _r.random((70, 4)); DUST = _r.random((50, 4))
def particles(f, t, P, col, up=False, n=50, speed=40):
    d = ImageDraw.Draw(f)
    for k in range(min(n, len(P))):
        x = (P[k, 0] * W + 20 * math.sin(t * 0.7 + k)) % W; y = (P[k, 1] * H + (-1 if up else 1) * t * (speed * (0.5 + P[k, 2]))) % H; r = 1.5 + 3 * P[k, 3]
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(80 + 120 * P[k, 2]),))

def indicator(f, txt, col=(255, 120, 60), on=True):
    d = ImageDraw.Draw(f)
    if on: d.text((540, 446), txt, font=F('title', 64), fill=col, anchor='mm')
    if on: f.alpha_composite(Image.fromarray(np.zeros((1, 1, 4), np.uint8)), (0, 0))

def stage(t):
    """returns (PIL RGBA, focus x, focus y, zoom)"""
    if t < S(0) + 7.5:
        f = bg('ext').copy(); return f, 540, 700, 1.0 + 0.25 * ease(t / (S(0) + 7.5))
    if t < S(1) - 0.3:
        f = bg('key').copy(); lt = t - S(0) - 7.5; return f, 620, 1050, 1.0 + 0.12 * ease(lt / 8)
    if t < S(3) - 0.3:
        f = bg('living').copy()
        put(f, spr('man', 860, **KEREM, larm='forward' if talk([1]) and int(t * 1.5) % 2 else 'down'), 330, 1560 + 3 * math.sin(t * 6) * talk([1]))
        put(f, spr('woman', 790, **ELIF, head_dx=1.5 * math.sin(t * 2) * talk([2])), 760, 1560)
        return f, 540, 1150, 1.06
    if t < S(4) - 0.3:
        f = bg('living').copy(); lt = t - S(3) + 0.3; return f, 540, 720, 1.0 + 0.6 * ease(lt / 8)
    if t < S(7) - 0.3:
        f = bg('living').copy()
        put(f, spr('woman', 700, **DENIZ, rarm='forward' if talk([4, 6]) else 'down'), 420, 1560)
        put(f, spr('woman', 790, **ELIF), 820, 1560)
        return f, 520, 1100, 1.1
    if t < S(7) + 5.5:
        f = bg('hall').copy(); lt = t - S(7) + 0.3; k = ease(lt / 4.0)
        if lt < 4.0: walker(f, 'child', 400, 120 + 380 * k, 1660, lt * 7, **ALI)
        else: put(f, spr('child', 400, **ALI, rarm='raise'), 500, 1660)
        indicator(f, '12'); return f, 540, 1100, 1.05
    if t < S(8) - 0.2:
        f = bg('panel').copy(); d = ImageDraw.Draw(f)
        c0 = S(7) + 5.5; n = int(min(12, max(0, (t - c0) / max(0.4, (E(7) - c0)) * 12 + 1)))
        for i in range(n):
            col = i % 2; row = i // 2; x = 400 + col * 280; y = 1560 - row * 200
            f.alpha_composite(GLOWB, (x - 120, y - 120))
        return f, 540, 1150, 1.08
    if t < S(11) - 0.3:
        f = bg('hall').copy(); indicator(f, '12')
        put(f, spr('child', 400, **ALI, head_dx=0 if talk([8, 10]) else 1), 430, 1660 - 6 * abs(math.sin(t * 5)) * talk([8, 10]))
        put(f, spr('man', 860, **KEREM, larm='forward' if talk([9]) else 'down'), 760, 1680)
        return f, 560, 1150, 1.06
    if t < S(12) - 0.4:
        f = bg('panel').copy(); lt = t - S(11) + 0.3; return f, 540, 360, 1.0 + 1.4 * ease(lt / (E(11) - S(11)))
    if t < S(13) + 4.0:
        f = bg('hall_night').copy(); lt = t - S(12) + 0.4; fl = int(lt * 7) % 11 == 0
        n = min(12, 1 + int(lt / (E(12) - S(12) + 0.4) * 12)); indicator(f, str(n), (255, 140, 70), not fl)
        return f, 540, 900, 1.0 + 0.15 * ease(lt / 14)
    if t < S(14) - 0.6:
        f = bg('hall_night').copy(); lt = t - S(13) - 4.0
        thirteen = lt > 2.2
        indicator(f, '13' if thirteen else '12', (255, 40, 30) if thirteen else (255, 140, 70), not (thirteen and int(t * 9) % 4 == 0))
        if thirteen: f.alpha_composite(RED_GLOW, (240, 240))
        op = ease((t - (E(13) - 1.6)) / 2.2); doors(f, op, t)
        return f, 540, 800 + 200 * ease(lt / 6), 1.0 + 0.25 * ease(lt / 6)
    f = bg('hall_night').copy(); indicator(f, '13', (255, 40, 30)); f.alpha_composite(RED_GLOW, (240, 240)); doors(f, 1.0, t)
    put(f, spr('child', 560, **dict(ALI, rim=(255, 90, 60))), 540, 1900)
    return f, 540, 1000, 1.08

GLOWB = Image.new('RGBA', (240, 240)); _g = ImageDraw.Draw(GLOWB); _g.ellipse([62, 62, 178, 178], fill=(255, 200, 120, 150)); GLOWB = GLOWB.filter(ImageFilter.GaussianBlur(18))
RED_GLOW = Image.new('RGBA', (600, 420)); ImageDraw.Draw(RED_GLOW).ellipse([150, 120, 450, 300], fill=(255, 40, 20, 110)); RED_GLOW = RED_GLOW.filter(ImageFilter.GaussianBlur(50))
def doors(f, op, t):
    if op <= 0: return
    d = ImageDraw.Draw(f); gap = 210 * op
    d.rectangle([540 - gap, 560, 540 + gap, 1500], fill=(6, 4, 4))
    inner = Image.new('RGBA', (int(2 * gap) + 1, 940)); id_ = ImageDraw.Draw(inner)
    for k in range(30):
        x = (ASH[k, 0] * 2 * gap + 15 * math.sin(t + k)); y = (ASH[k, 1] * 940 - t * 40 * (0.5 + ASH[k, 2])) % 940
        id_.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 120 + int(80 * ASH[k, 3]), 60, 200))
    gl = Image.new('RGBA', inner.size); ImageDraw.Draw(gl).ellipse([-gap * 0.5, 500, gap * 2.5, 1300], fill=(160, 40, 20, 120)); inner.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    f.alpha_composite(inner, (int(540 - gap), 560))
    d.rectangle([330, 560, 540 - gap, 1500], fill=(52, 54, 56)); d.rectangle([540 + gap, 560, 750, 1500], fill=(52, 54, 56))

def subtitle(img, t):
    cur = [l for l in L if l['start'] - 0.1 < t < l['end'] + 0.25]
    if not cur: return img
    l = cur[0]; txt = l['text']; f = F('bold', 44); words = txt.split(); lines = []; s = ''
    dd = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    for w in words:
        if dd.textlength(s + ' ' + w, font=f) > 900 and s: lines.append(s); s = w
        else: s = (s + ' ' + w).strip()
    lines.append(s)
    # show at most 2 lines: page through long narration in step with its duration
    pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]; pg = pages[min(len(pages) - 1, int((t - l['start']) / max(0.1, l['end'] - l['start']) * len(pages)))]
    im = Image.fromarray(img).convert('RGBA'); lay = Image.new('RGBA', im.size); d = ImageDraw.Draw(lay)
    y0 = 1560 - 34 * (len(pg) - 1)
    for k, s in enumerate(pg):
        d.text((540, y0 + k * 66), s, font=f, fill=(255, 255, 255, 240), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 220))
    im.alpha_composite(lay); return np.asarray(im.convert('RGB'))

def frame_at(t):
    global T_NOW
    T_NOW = t
    if t > E(14) + 0.5:   # hard cut + end card
        lt = t - E(14) - 0.5; img = np.zeros((H, W, 3), np.uint8)
        if lt > 0.9:
            im = Image.fromarray(img); d = ImageDraw.Draw(im); a = int(255 * ease((lt - 0.9) / 0.8))
            d.text((540, 860), 'APARTMAN 13', font=F('title', 96), fill=(a, int(a * .2), int(a * .15)), anchor='mm')
            d.text((540, 980), '2. bölüm yakında · Takipte kal', font=F('bold', 44), fill=(a, a, a), anchor='mm'); img = np.asarray(im)
        return img
    f, fx, fy, z = stage(t)
    if t < S(0) + 7.5: particles(f, t, DUST, (255, 220, 190), n=30, speed=12)
    if S(12) - 0.4 < t: particles(f, t, ASH, (255, 140, 90), up=True, n=40 if t > S(14) - 0.6 else 10, speed=30)
    img = np.asarray(f.convert('RGB'), np.float32); img = cam(img, fx, fy, z)
    if S(12) - 0.4 < t < S(14) - 0.6: img *= 0.85 + 0.15 * (math.sin(t * 13) * math.sin(t * 7.1) > -0.6)          # flickering hall light
    if abs(t - STING1) < 0.25 or abs(t - STING2) < 0.25: img = img * 1.0 + 70 * (1 - abs(t - (STING1 if abs(t - STING1) < 0.25 else STING2)) / 0.25)
    if t < 3.6:
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); a = int(255 * ease((t - 0.4) / 0.8) * (1 - ease((t - 2.8) / 0.8)))
        d.text((540, 380), 'APARTMAN 13', font=F('title', 100), fill=(240, 228, 210, a), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, a))
        d.text((540, 490), '1. Bölüm · Ucuz Kira', font=F('serif', 54), fill=(240, 228, 210, a), anchor='mm'); img = np.asarray(im.convert('RGB'), np.float32)
    if t < 0.6: img *= t / 0.6
    img = np.clip(img, 0, 255).astype(np.uint8)
    return subtitle(img, t)
STING1 = E(11) - 1.3          # "kapkaraydı"
STING2 = S(13) + 6.2          # 13 lights up

def render(k, n):
    NF = int(TOTAL * FPS); i0, i1 = NF * k // n, NF * (k + 1) // n; tmp = f'{D0}/p{k}.tmp.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): enc.stdin.write(frame_at(i / FPS).tobytes())
    enc.stdin.close()
    if enc.wait() == 0: os.replace(tmp, f'{D0}/p{k}.mp4')

def mix():
    n = int(TOTAL * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(1); A = np.zeros(n)
    T_ = lambda d: np.arange(int(d * SR)) / SR
    def add(t0, x, g=1.0):
        s = int(t0 * SR); e = min(n, s + len(x))
        if e > s: A[s:e] += x[:e - s] * g
    def win(a, b, f=0.6): return np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
    def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    noise = rng.normal(0, 1, n)
    A += lp(noise, 300) * 4 * 0.10 * win(0, S(1) - 0.3)                                   # outdoor wind
    A += (0.4 * np.sin(2 * np.pi * 50 * tt) + 0.2 * np.sin(2 * np.pi * 100 * tt)) * 0.02 * win(S(7) - 0.3, S(12))   # fluorescent hum
    drone = np.sin(2 * np.pi * 41 * tt) * 0.5 + np.sin(2 * np.pi * 61.5 * tt) * 0.3 + np.sin(2 * np.pi * (82 + 0.6 * np.sin(tt * 0.3)) * tt) * 0.2
    A += drone * (0.03 + 0.09 * np.clip((tt - S(11)) / (E(14) - S(11)), 0, 1)) * win(0, E(14) + 0.5, 1.5)
    for k in range(6):                                                                      # keys jingle
        add(S(0) + 8.0 + k * 0.07, np.sin(2 * np.pi * (2600 + 600 * k) * T_(0.25)) * np.exp(-18 * T_(0.25)), 0.08)
    add(S(7) + 4.2, sum(np.sin(2 * np.pi * f * T_(1.6)) for f in (880, 1320)) * np.exp(-3 * T_(1.6)) * 0.5, 0.25)    # ding
    motor = (lp(noise, 40) * 1.5 + 0.5 * np.sin(2 * np.pi * 70 * tt)) * win(S(12) + 1.0, S(13) + 4.0, 1.0)
    A += motor * 0.10
    clunk = lp(rng.normal(0, 1, int(0.4 * SR)), 30) * np.exp(-10 * T_(0.4)) * 3; add(S(13) + 4.0, clunk, 0.8)
    def sting(t0, g=1.0):
        d = 2.2; x = T_(d); cl = sum(np.sin(2 * np.pi * f * x * (1 + 0.004 * np.sin(2 * np.pi * 6 * x))) for f in (740, 784, 830, 1046, 1108))
        imp = np.sin(2 * np.pi * 45 * x * (1 - 0.3 * x / d)) * np.exp(-3 * x) * 3 + lp(rng.normal(0, 1, len(x)), 6) * np.exp(-12 * x) * 2
        add(t0, (cl * 0.25 * np.exp(-1.2 * x) + imp) * g)
    sting(STING1, 0.7); sting(STING2, 0.9)
    door = lp(rng.normal(0, 1, int(2.4 * SR)), 80) * np.sin(np.pi * T_(2.4) / 2.4) * 2; add(E(13) - 1.6, door, 0.4)
    sting(E(14) + 0.5, 1.3)                                                                   # final hit, then silence
    A[int((E(14) + 0.5 + 2.2) * SR):] *= 0
    # sparse piano motif
    def pn(f0, d=3.0): x = T_(d); return sum(a * np.sin(2 * np.pi * f0 * h * x) * np.exp(-(1.4 + h) * x) for h, a in ((1, 1), (2, .4), (3, .2)))
    for j, m in enumerate([64, 67, 63, 64, 60, 59]):
        add(1.0 + j * 2.6, pn(440 * 2 ** ((m - 69) / 12)), 0.05)
    for j, m in enumerate([52, 55, 51, 52]): add(S(3) + j * 2.4, pn(440 * 2 ** ((m - 69) / 12)), 0.05)
    w = wave.open(f'{D0}/vo.wav'); V = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; V = np.pad(V, (0, max(0, n - len(V))))[:n]
    ve = lp(np.abs(V), 2400); duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1); M = V + A * duck
    M = M / np.abs(M).max() * 0.9
    with wave.open(f'{D0}/mix_pre.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D0}/mix_pre.wav', '-af', 'acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.0,aresample=48000', '-ar', '48000', '-ac', '2', f'{D0}/mix.wav'], check=True)

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'still':
        ims = [Image.fromarray(frame_at(float(x))).resize((216, 384)) for x in sys.argv[2:]]
        cols = 8; s = Image.new('RGB', (216 * cols, 384 * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims): s.paste(im, (216 * (i % cols), 384 * (i // cols)))
        s.save('/tmp/cs/a1.jpg')
    elif c == 'part': render(int(sys.argv[2]), int(sys.argv[3]))
    elif c == 'mix': mix()
