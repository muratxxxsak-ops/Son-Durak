"""Apartman 13 · 2. Bölüm "Kurallar" – render (core from b01)."""
import sys
_src = open('/home/claude/apt13/b01/ep.py').read().rsplit("if __name__ == '__main__':", 1)[0].replace("D0 = '/home/claude/apt13/b01'", "D0 = '/home/claude/apt13/b06'").replace("STING1 = E(11) - 1.3", "STING1 = 0").replace("STING2 = S(13) + 6.2", "STING2 = 0")
exec(_src)
LAST = len(L) - 1
def phone(f, txt):
    d = ImageDraw.Draw(f); d.rounded_rectangle([560, 1150, 700, 1230], 14, fill=(30, 40, 60)); d.text((630, 1190), txt, font=F('bold', 40), fill=(200, 220, 255), anchor='mm')
    f.alpha_composite(PGLOW, (430, 990))
PGLOW = Image.new('RGBA', (400, 400)); ImageDraw.Draw(PGLOW).ellipse([100, 100, 300, 300], fill=(120, 160, 255, 90)); PGLOW = PGLOW.filter(ImageFilter.GaussianBlur(40))
DZ_N = dict(DENIZ, rim=(150, 170, 230))
EPNO, TITLE = 6, "Ali'nin Arkadaşı"
AL_D = dict(ALI, rim=(255, 230, 200), light=(0.6, -0.8)); EL_D = dict(ELIF, rim=(255, 230, 200)); DZ_D = dict(DENIZ, rim=(255, 230, 200))
def dark(n, k=(0.35, 0.38, 0.5)):
    f = bg(n).copy(); a = np.asarray(f, np.float32); a[..., :3] *= np.array(k); return Image.fromarray(a.astype(np.uint8), 'RGBA')
KN = None
def note(f, k):
    if k <= 0: return
    d = ImageDraw.Draw(f); txt = ['Cuma gecesi. Saat üç.', 'Asansörde bekliyorum.']
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf', 44)
    for i, s in enumerate(txt):
        n = int(len(s) * min(1, max(0, k * 2 - i))); d.text((330, 1010 + i * 60), s[:n], font=fnt, fill=(14, 14, 18))
def stage(t):
    global KN
    if KN is None: KN = dark('kids_room')
    if t < S(1) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D, rarm='raise' if int(t * 2) % 2 else 'forward'), 600, 1600 - 10 * abs(math.sin(t * 4)))
        return f, 560, 1150, 1.05 + 0.1 * ease(t / S(1))
    if t < S(5) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D, rarm='forward' if talk([2, 4]) else 'down'), 600, 1600)
        put(f, spr('woman', 790, **EL_D), 860, 1600); put(f, spr('woman', 700, **DZ_D, rarm='forward' if talk([3]) else 'down'), 200, 1600)
        return f, 540, 1150, 1.06
    if t < S(6) - 0.3:
        f = bg('kids_room').copy(); return f, 470, 700, 1.0 + 1.0 * ease((t - S(5) + 0.3) / 6)
    if t < S(8) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D), 600, 1600); put(f, spr('woman', 790, **EL_D, rarm='forward' if talk([6]) else 'down'), 860, 1600)
        return f, 600, 1150, 1.08
    if t < S(10) - 0.3:
        f = KN.copy(); put(f, spr('woman', 790, **dict(EL_D, rim=(150, 170, 230))), 960, 1640); return f, 500, 900, 1.0 + 0.4 * ease((t - S(8)) / 10)
    if t < S(10) - 0.3:
        f = KN.copy(); put(f, spr('child', 300, **dict(AL_D, rim=(150, 170, 230))), 330, 1150); return f, 420, 900, 1.25
    f = bg('kids_room').copy(); note(f, ease((t - S(10) - 2.0) / (E(LAST) - S(10) - 2.0)))
    return f, 470, 1030, 1.0 + 0.9 * ease((t - S(10) + 0.3) / 6)
STING1 = S(5) + 5.0
STING2 = E(LAST) - 0.6
TENSE0 = S(5)
FLICK = lambda t: S(8) < t < S(11)
SFX = [('tap', S(8) + 6.0), ('tap', S(8) + 6.3), ('tap', S(8) + 6.6), ('tap', S(8) + 7.3)]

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
    if FLICK(t): img *= 0.88 + 0.12 * (math.sin(t * 11) * math.sin(t * 6.3) > -0.7)
    for st in (STING1, STING2):
        if abs(t - st) < 0.25: img = img + 70 * (1 - abs(t - st) / 0.25)
    if t < 3.6:
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); a = int(255 * ease((t - 0.4) / 0.8) * (1 - ease((t - 2.8) / 0.8)))
        d.text((540, 380), 'APARTMAN 13', font=F('title', 100), fill=(240, 228, 210, a), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, a))
        d.text((540, 490), f'{EPNO}. Bölüm · {TITLE}', font=F('serif', 54), fill=(240, 228, 210, a), anchor='mm'); img = np.asarray(im.convert('RGB'), np.float32)
    if t < 0.6: img *= t / 0.6
    return subtitle(np.clip(img, 0, 255).astype(np.uint8), t)

def mix():
    n = int(TOTAL * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(EPNO); A = np.zeros(n)
    T_ = lambda d: np.arange(int(d * SR)) / SR
    def add(t0, x, g=1.0):
        s = int(t0 * SR); e = min(n, s + len(x))
        if e > s: A[s:e] += x[:e - s] * g
    def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    def win(a, b, f=0.6): return np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
    drone = np.sin(2 * np.pi * 41 * tt) * 0.5 + np.sin(2 * np.pi * 61.5 * tt) * 0.3 + np.sin(2 * np.pi * (82 + 0.6 * np.sin(tt * 0.3)) * tt) * 0.2
    A += drone * (0.03 + 0.09 * np.clip((tt - TENSE0) / (E(LAST) - TENSE0), 0, 1)) * win(0, E(LAST) + 0.5, 1.5)
    def knock(t0): add(t0, lp(rng.normal(0, 1, int(0.14 * SR)), 3) * np.exp(-28 * T_(0.14)) * 3 + np.sin(2 * np.pi * 90 * T_(0.14)) * np.exp(-25 * T_(0.14)) * 2, 0.7)
    def motor(a, b): A[int(a * SR):int(b * SR)] += ((lp(rng.normal(0, 1, n), 40) * 1.5 + 0.5 * np.sin(2 * np.pi * 70 * tt)) * 0.10 * win(a, b, 1.0))[int(a * SR):int(b * SR)]
    def ding(t0): add(t0, sum(np.sin(2 * np.pi * f * T_(1.6)) for f in (880, 1320)) * np.exp(-3 * T_(1.6)) * 0.5, 0.25)
    def creak(t0): add(t0, np.sin(2 * np.pi * (300 + 200 * np.sin(2 * np.pi * 3 * T_(0.6))) * T_(0.6)) * np.exp(-3 * T_(0.6)) * 0.4 + lp(rng.normal(0, 1, int(0.6 * SR)), 20) * 0.6, 0.4)
    def breath(t0): add(t0, lp(rng.normal(0, 1, int(1.6 * SR)), 30) * np.sin(np.pi * T_(1.6) / 1.6), 0.5)
    def tap(t0): add(t0, np.sin(2 * np.pi * 1600 * T_(0.05)) * np.exp(-80 * T_(0.05)), 0.35)
    def fire(a, b): A[int(a * SR):int(b * SR)] += (lp(rng.normal(0, 1, n), 12) * 0.5 * win(a, b, 1.0))[int(a * SR):int(b * SR)] * 0.25
    def sting(t0, g=1.0):
        d = 2.2; x = T_(d); cl = sum(np.sin(2 * np.pi * f * x * (1 + 0.004 * np.sin(2 * np.pi * 6 * x))) for f in (740, 784, 830, 1046, 1108))
        imp = np.sin(2 * np.pi * 45 * x * (1 - 0.3 * x / d)) * np.exp(-3 * x) * 3 + lp(rng.normal(0, 1, len(x)), 6) * np.exp(-12 * x) * 2
        add(t0, (cl * 0.25 * np.exp(-1.2 * x) + imp) * g)
    for kind, *args in SFX: locals()[kind](*args)
    sting(STING1, 0.7); sting(STING2, 0.85); sting(E(LAST) + 0.5, 1.3)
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
        s.save('/tmp/cs/b06.jpg')
    elif c == 'part': render(int(sys.argv[2]), int(sys.argv[3]))
    elif c == 'mix': mix()
