"""Apartman 13 · 2. Bölüm "Kurallar" – render (core from b01)."""
import sys
_src = open('/home/claude/apt13/b01/ep.py').read().rsplit("if __name__ == '__main__':", 1)[0].replace("D0 = '/home/claude/apt13/b01'", "D0 = '/home/claude/apt13/b02'").replace("STING1 = E(11) - 1.3", "STING1 = 0").replace("STING2 = S(13) + 6.2", "STING2 = 0")
exec(_src)
EPNO, TITLE = 2, 'Kurallar'
LAST = len(L) - 1
RULES = ['1. Saat 03:00\'te asansöre binmeyin.', '2. Kapınız üç kez çalınırsa açmayın.', '    Dört kez çalınırsa açabilirsiniz.', '3. 13 yazısını sesli okumayın.',
         '4. Kiranızı ayın 13\'ünde, elden,', '    kapıcıya verin.', '5. 9. kattaki kapalı daireye, ışığı', '    yanarken bakmayın.', '6. Sizi adınızla çağıran sesi', '    takip etmeyin. Anneniz bile olsa.']
RT = [0.4, 5.0, 7.0, 11.0]                     # rule line reveal offsets inside line 3
RT2 = [0.3, 2.5, 5.5, 7.5, 11.5, 13.5]         # inside line 4
HAND = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf', 40)
def paper(t, back=False, k7=0.0, rot=-3):
    p = Image.new('RGBA', (900, 1240), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, 899, 1239], 10, fill=(226, 206, 150, 255))
    for k in range(40): d.line([(0, 120 + k * 28), (900, 120 + k * 28)], (214, 192, 140, 255), 1)
    edge = Image.new('L', p.size, 0); ImageDraw.Draw(edge).rounded_rectangle([0, 0, 899, 1239], 10, outline=255, width=40); edge = edge.filter(ImageFilter.GaussianBlur(25))
    brown = Image.new('RGBA', p.size, (150, 100, 50, 255)); brown.putalpha(edge.point(lambda v: int(v * 0.55))); p.alpha_composite(brown)
    if not back:
        d = ImageDraw.Draw(p); d.text((450, 90), 'SÜKÛN APARTMANI KURALLARI', font=F('bold', 40), fill=(70, 40, 30), anchor='mm')
        shown = 0
        if t >= S(3) - 0.2: shown = sum(1 for o in RT if t > S(3) + o) + (0 if t < S(4) else 0)
        idx = [0, 1, 2, 3]; idx2 = [4, 5, 6, 7, 8, 9]
        lines = [RULES[i] for i, o in zip(idx, RT) if t > S(3) + o] + [RULES[i] for i, o in zip(idx2, RT2) if t > S(4) + o]
        if t > E(4): lines = RULES
        for k, s in enumerate(lines): d.text((60, 200 + k * 92), s, font=HAND, fill=(40, 30, 70))
        d.text((840, 1160), '— H. Efendi, kapıcı', font=HAND, fill=(60, 40, 40), anchor='rm')
    else:
        d = ImageDraw.Draw(p)
        if k7 > 0:
            txt = ['7. Çocuklara on üçüncü kattan', '    bahsetmeyin. Onlar zaten biliyor.']
            for i, s in enumerate(txt):
                a = int(255 * min(1, max(0, k7 * 2 - i)))
                d.text((70, 560 + i * 80), s, font=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf', 46), fill=(120, 20, 20, a))
    return p.rotate(rot, resample=Image.BICUBIC, expand=True)

def stage(t):
    if t < S(1) - 0.3:
        f = bg('door_in').copy(); lt = t
        k = ease((t - S(0) - 3.0) / 2.5); x = 540 - 80 * k
        pp = Image.new('RGBA', (220, 60)); ImageDraw.Draw(pp).polygon([(0, 30), (200, 0), (220, 40), (20, 60)], fill=(226, 206, 150, 255))
        if k > 0: f.alpha_composite(pp, (int(x - 110), int(1480 + 40 * k)))
        return f, 540, 1350, 1.0 + 0.3 * ease(t / 12)
    if t < S(2) - 0.3:
        f = bg('door_in').copy(); pp = Image.new('RGBA', (220, 60)); ImageDraw.Draw(pp).polygon([(0, 30), (200, 0), (220, 40), (20, 60)], fill=(226, 206, 150, 255)); f.alpha_composite(pp, (350, 1520))
        put(f, spr('woman', 700, **DENIZ, rarm='forward'), 760, 1600)
        return f, 600, 1300, 1.12
    if t < S(5) - 0.3:
        f = bg('kitchen_night').copy() if False else Image.new('RGBA', (W, H), (34, 28, 24, 255))
        f.alpha_composite(TABLE)
        pp = paper(t); f.alpha_composite(pp, ((W - pp.width) // 2, 300))
        return f, 540, 900 if t < S(4) else 1150, 1.05 + 0.1 * ease((t - S(2)) / 30)
    if t < S(8) - 0.3:
        f = bg('living').copy()
        put(f, spr('man', 860, **KEREM, larm='forward' if talk([5]) and int(t * 1.5) % 2 else 'down', head_dx=2 if talk([5]) else 0), 300, 1560)
        put(f, spr('woman', 790, **ELIF, rarm='forward' if talk([6]) else 'down'), 600, 1560)
        put(f, spr('woman', 700, **DENIZ), 860, 1560)
        return f, 560, 1150, 1.06
    if t < S(9) - 0.3:
        f = bg('kitchen_night').copy(); lt = t - S(8) + 0.3; k = ease((lt - 4.0) / 3.0)
        d = ImageDraw.Draw(f); d.rectangle([380, 1090 + 60 * k, 700, 1230 + 60 * k], fill=(70, 64, 58)); d.rectangle([510, 1150 + 60 * k, 570, 1166 + 60 * k], fill=(160, 150, 130))
        put(f, spr('woman', 790, **dict(ELIF, rim=(150, 170, 220)), rarm='forward'), 540 + 60 * (1 - ease(lt / 3)), 1500)
        return f, 560, 1150, 1.08
    if t < S(11) - 0.4:
        f = Image.new('RGBA', (W, H), (14, 12, 12, 255)); lt = t - S(9) + 0.3
        pp = paper(t, back=True, k7=0.0, rot=2); f.alpha_composite(pp, ((W - pp.width) // 2, 300))
        return f, 540, 900, 1.0 + 0.3 * ease(lt / 10)
    f = Image.new('RGBA', (W, H), (10, 8, 8, 255)); k7 = ease((t - S(11) + 0.2) / (E(11) - S(11) + 0.2))
    pp = paper(t, back=True, k7=k7, rot=2); f.alpha_composite(pp, ((W - pp.width) // 2, 300))
    f.alpha_composite(RED_GLOW.resize((900, 640)), (90, 560))
    return f, 540, 1000, 1.3 + 0.2 * ease((t - S(11)) / 6)

TABLE = Image.new('RGBA', (W, H)); _d = ImageDraw.Draw(TABLE)
for k in range(30): _d.line([(0, k * 64), (W, k * 64 + 20)], (44, 34, 28, 255), 6)
STING1 = S(10) + 0.6          # "yedinci bir kural"
STING2 = E(11) - 0.4

def frame_at(t):
    global T_NOW
    T_NOW = t
    if t > E(LAST) + 0.5:
        lt = t - E(LAST) - 0.5; img = np.zeros((H, W, 3), np.uint8)
        if lt > 0.9:
            im = Image.fromarray(img); d = ImageDraw.Draw(im); a = int(255 * ease((lt - 0.9) / 0.8))
            d.text((540, 860), 'APARTMAN 13', font=F('title', 96), fill=(a, int(a * .2), int(a * .15)), anchor='mm')
            d.text((540, 980), f'{EPNO + 1}. bölüm yakında · Takipte kal', font=F('bold', 44), fill=(a, a, a), anchor='mm'); img = np.asarray(im)
        return img
    f, fx, fy, z = stage(t)
    img = np.asarray(f.convert('RGB'), np.float32); img = cam(img, fx, fy, z)
    if t > S(8): img *= 0.9 + 0.1 * (math.sin(t * 11) * math.sin(t * 6.3) > -0.7)
    for st in (STING1, STING2):
        if abs(t - st) < 0.25: img = img + 70 * (1 - abs(t - st) / 0.25)
    if t < 3.6:
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); a = int(255 * ease((t - 0.4) / 0.8) * (1 - ease((t - 2.8) / 0.8)))
        d.text((540, 380), 'APARTMAN 13', font=F('title', 100), fill=(240, 228, 210, a), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, a))
        d.text((540, 490), f'{EPNO}. Bölüm · {TITLE}', font=F('serif', 54), fill=(240, 228, 210, a), anchor='mm'); img = np.asarray(im.convert('RGB'), np.float32)
    if t < 0.6: img *= t / 0.6
    return subtitle(np.clip(img, 0, 255).astype(np.uint8), t)

def mix():
    n = int(TOTAL * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(2); A = np.zeros(n)
    T_ = lambda d: np.arange(int(d * SR)) / SR
    def add(t0, x, g=1.0):
        s = int(t0 * SR); e = min(n, s + len(x))
        if e > s: A[s:e] += x[:e - s] * g
    def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    def win(a, b, f=0.6): return np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
    drone = np.sin(2 * np.pi * 41 * tt) * 0.5 + np.sin(2 * np.pi * 61.5 * tt) * 0.3 + np.sin(2 * np.pi * (82 + 0.6 * np.sin(tt * 0.3)) * tt) * 0.2
    A += drone * (0.03 + 0.09 * np.clip((tt - S(8)) / (E(LAST) - S(8)), 0, 1)) * win(0, E(LAST) + 0.5, 1.5)
    rustle = lp(rng.normal(0, 1, int(0.9 * SR)), 4) * np.sin(np.pi * T_(0.9) / 0.9); add(S(0) + 3.0, rustle, 0.25); add(S(2) - 0.5, rustle, 0.2); add(S(9) - 0.6, rustle, 0.25)
    clock = np.zeros(n)
    for k in range(int(TOTAL)): add(k + 0.0, np.sin(2 * np.pi * 2200 * T_(0.02)) * np.exp(-300 * T_(0.02)), 0.05 * (S(2) < k < S(5)))
    drawer = lp(rng.normal(0, 1, int(0.7 * SR)), 50) * np.exp(-4 * T_(0.7)) * 2; add(S(8) + 4.0, drawer, 0.5)
    def sting(t0, g=1.0):
        d = 2.2; x = T_(d); cl = sum(np.sin(2 * np.pi * f * x * (1 + 0.004 * np.sin(2 * np.pi * 6 * x))) for f in (740, 784, 830, 1046, 1108))
        imp = np.sin(2 * np.pi * 45 * x * (1 - 0.3 * x / d)) * np.exp(-3 * x) * 3 + lp(rng.normal(0, 1, len(x)), 6) * np.exp(-12 * x) * 2
        add(t0, (cl * 0.25 * np.exp(-1.2 * x) + imp) * g)
    sting(STING1, 0.7); sting(STING2, 0.8); sting(E(LAST) + 0.5, 1.3)
    A[int((E(LAST) + 0.5 + 2.2) * SR):] *= 0
    def pn(f0, d=3.0): x = T_(d); return sum(a * np.sin(2 * np.pi * f0 * h * x) * np.exp(-(1.4 + h) * x) for h, a in ((1, 1), (2, .4), (3, .2)))
    for j, m in enumerate([64, 67, 63, 64, 60, 59]): add(1.0 + j * 2.6, pn(440 * 2 ** ((m - 69) / 12)), 0.05)
    w = wave.open(f'{D0}/vo.wav'); V = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; V = np.pad(V, (0, max(0, n - len(V))))[:n]
    ve = lp(np.abs(V), 2400); duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1); M = V + A * duck; M = M / np.abs(M).max() * 0.9
    with wave.open(f'{D0}/mix_pre.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D0}/mix_pre.wav', '-af', 'acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.0,aresample=48000', '-ar', '48000', '-ac', '2', f'{D0}/mix.wav'], check=True)

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'still':
        ims = [Image.fromarray(frame_at(float(x))).resize((216, 384)) for x in sys.argv[2:]]
        cols = 8; s = Image.new('RGB', (216 * cols, 384 * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims): s.paste(im, (216 * (i % cols), 384 * (i // cols)))
        s.save('/tmp/cs/a2.jpg')
    elif c == 'part': render(int(sys.argv[2]), int(sys.argv[3]))
    elif c == 'mix': mix()
