"""gen.py <dir> : build <dir>/ep.py from b03 core + <dir>/stage.py (EPNO, TITLE, stage(), STING1, STING2, SFX, FLICK)"""
import sys, re
d = sys.argv[1]
src = open('b03/ep.py').read()
a = src.index('EPNO, TITLE'); b = src.index('def frame_at(t):'); m0 = src.index('def mix():'); m1 = src.rindex("if __name__ == '__main__':")
head = src[:a].replace('/home/claude/apt13/b03', f'/home/claude/apt13/{d}')
helpers = src[a:b]
helpers = helpers[helpers.index('def phone'):helpers.index('def stage')]
frame = src[b:m0].replace("if S(3) < t < S(11): img *= 0.88 + 0.12 * (math.sin(t * 11) * math.sin(t * 6.3) > -0.7)", "if FLICK(t): img *= 0.88 + 0.12 * (math.sin(t * 11) * math.sin(t * 6.3) > -0.7)")
mix = '''def mix():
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

'''
main = src[m1:].replace('/tmp/cs/a3.jpg', f'/tmp/cs/{d}.jpg')
open(f'{d}/ep.py', 'w').write(head + 'LAST = len(L) - 1\n' + helpers + open(f'{d}/stage.py').read() + '\n' + frame + mix + main)
