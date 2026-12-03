"""Apartman 13 · 2. Bölüm "Kurallar" – render (core from b01)."""
import sys
_src = open('/home/claude/apt13/b01/ep.py').read().rsplit("if __name__ == '__main__':", 1)[0].replace("D0 = '/home/claude/apt13/b01'", "D0 = '/home/claude/apt13/b03'").replace("STING1 = E(11) - 1.3", "STING1 = 0").replace("STING2 = S(13) + 6.2", "STING2 = 0")
exec(_src)
EPNO, TITLE = 3, '03:00'
LAST = len(L) - 1
def phone(f, txt):
    d = ImageDraw.Draw(f); d.rounded_rectangle([560, 1150, 700, 1230], 14, fill=(30, 40, 60)); d.text((630, 1190), txt, font=F('bold', 40), fill=(200, 220, 255), anchor='mm')
    f.alpha_composite(PGLOW, (430, 990))
PGLOW = Image.new('RGBA', (400, 400)); ImageDraw.Draw(PGLOW).ellipse([100, 100, 300, 300], fill=(120, 160, 255, 90)); PGLOW = PGLOW.filter(ImageFilter.GaussianBlur(40))
DZ_N = dict(DENIZ, rim=(150, 170, 230))
def stage(t):
    if t < S(2) - 0.3:
        f = bg('bedroom').copy(); phone(f, '02:59' if t < S(1) - 0.2 else '03:00')
        sh = 4 * math.sin(t * 40) * (S(1) + 3 < t < S(2))
        return f, 560 + sh, 1150, 1.0 + 0.3 * ease(t / S(2))
    if t < S(3) - 0.3:
        f = bg('bedroom').copy(); put(f, spr('woman', 700, **DZ_N), 520, 1560); phone(f, '03:00'); return f, 540, 1150, 1.15
    if t < S(4) - 0.3:
        f = bg('hall_night').copy(); lt = t - S(3) + 0.3; k = ease(lt / 6)
        n = 10 + min(2, int(max(0, lt - 6) / 2.2)); indicator(f, str(n), (255, 140, 70), int(t * 2) % 2 == 0 or lt > 11)
        walker(f, 'woman', 700, 80 + 300 * k, 1700, lt * 6, **DZ_N) if lt < 6 else put(f, spr('woman', 700, **DZ_N), 380, 1700)
        return f, 540, 1100, 1.05
    if t < S(6) - 0.3:
        f = bg('hall_night').copy(); indicator(f, '12', (255, 140, 70)); doors(f, ease((t - S(4) - 1.5) / 2.0), t)
        put(f, spr('woman', 700, **DZ_N, rarm='forward' if t > S(5) else 'down'), 380, 1700)
        return f, 540, 1050, 1.05 + 0.1 * ease((t - S(4)) / 15)
    if t < S(9) - 0.3:
        f = bg('cabin').copy(); lt = t - S(6) + 0.3
        mir = Image.new('RGBA', (W, H)); put(mir, spr('woman', 820, **dict(DZ_N, rim=(140, 150, 170))), 540, 1440)
        if t > S(7) - 0.2:
            a = ease((t - S(7) + 0.2) / 1.2) * (0.6 + 0.4 * (int(t * 8) % 5 != 0))
            put(mir, spr('man', 980, rim=(150, 40, 30), light=(0, -1), col=(4, 4, 6)), 690, 1440, alpha=a)
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rectangle([290, 320, 790, 1440], fill=255)
        mir.putalpha(Image.fromarray(np.minimum(np.asarray(mir.getchannel('A')), np.asarray(mk)))); f.alpha_composite(mir)
        return f, 600 if t > S(7) else 540, 760 if t > S(7) else 900, 1.0 + (0.6 * ease((t - S(7)) / 3) if t > S(7) else 0.1 * ease(lt / 10))
    if t < S(10) - 0.3:
        f = bg('door_in').copy(); arr = np.asarray(f, np.float32); arr[..., :3] *= np.array([0.35, 0.38, 0.5]); f = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        k = ease((t - S(9)) / 4); put(f, spr('woman', 760, **DZ_N), 540 + 200 * (1 - k), 1640 - 60 * (1 - k))
        return f, 540, 1200, 1.08
    if t < S(11) - 0.4:
        f = bg('hall_night').copy(); lt = t - S(10) + 0.3; n = '13' if lt > 2.0 else '12'
        indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (n == '13' and int(t * 9) % 4 == 0))
        if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
        return f, 540, 500, 1.6
    f = bg('panel').copy(); d = ImageDraw.Draw(f); x, y = 470, 300
    for r in range(4, 40, 6): d.ellipse([x - r * 0.75, y - r, x + r * 0.75, y + r], outline=(60, 50, 44, 200), width=2)
    lt = t - S(11) + 0.4
    return f, 500, 330, 1.0 + 1.8 * ease(lt / (E(11) - S(11) + 0.4))
STING1 = S(7) + 0.4
STING2 = S(10) + 2.0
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
    if S(3) < t < S(11): img *= 0.88 + 0.12 * (math.sin(t * 11) * math.sin(t * 6.3) > -0.7)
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
    motor = (lp(rng.normal(0, 1, n), 40) * 1.5 + 0.5 * np.sin(2 * np.pi * 70 * tt)); A += motor * 0.10 * (win(S(1) + 1.0, S(4) + 1.0, 1.0) + win(S(9) + 8.0, S(11) - 0.4, 1.0))
    for k in range(2): add(S(9) + 4.5 + k * 0.5, lp(rng.normal(0, 1, int(0.12 * SR)), 3) * np.exp(-30 * T_(0.12)) * 2, 0.6)
    add(S(4) + 0.2, sum(np.sin(2 * np.pi * f * T_(1.6)) for f in (880, 1320)) * np.exp(-3 * T_(1.6)) * 0.5, 0.25)
    clock = np.zeros(n)
    for k in range(int(TOTAL)): add(k + 0.0, np.sin(2 * np.pi * 2200 * T_(0.02)) * np.exp(-300 * T_(0.02)), 0.05 * (k < S(2)))
    breath = lp(rng.normal(0, 1, int(1.6 * SR)), 30) * np.sin(np.pi * T_(1.6) / 1.6); add(S(7) + 1.2, breath, 0.5); add(S(8) + 1.0, breath, 0.4)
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
        s.save('/tmp/cs/a3.jpg')
    elif c == 'part': render(int(sys.argv[2]), int(sys.argv[3]))
    elif c == 'mix': mix()
