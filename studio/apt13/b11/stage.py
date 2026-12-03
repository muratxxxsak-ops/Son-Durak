EPNO, TITLE = 11, 'Emir'
exec(open('/home/claude/apt13/sc.py').read())
def rec(f, t, lt, on=True):
    d = ImageDraw.Draw(f); d.rounded_rectangle([420, 1180, 660, 1300], 16, fill=(30, 30, 34)); d.ellipse([450, 1210, 510, 1270], fill=(60, 60, 66))
    if on and int(t * 2) % 2: d.ellipse([600, 1200, 630, 1230], fill=(255, 40, 30)); glow(f, 615, 1215, (255, 40, 30), 80, 120)
def wave_(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(6, 6, 10))
    amp = 30 + (300 if lt > 1.0 else 0) * (0.5 + 0.5 * math.sin(t * 7))
    pts = [(x, 960 + amp * math.sin(x * 0.05 + t * 9) * math.sin(x * 0.007)) for x in range(0, W, 8)]
    d.line(pts, fill=(255, 60, 40), width=5); sign(f, '03:00:13', 540, 600, 80, (200, 200, 210))
def clock(f, t, lt):
    rec(f, t, lt); sign(f, '03:01', 540, 700, 160, (255, 60, 40), 230)
SC = [
    dict(u=1, bg='hall', cam=(540, 1100, 1.0, 1.1)),
    dict(u=4, bg='hall', cast=[('D', 330, 1650, [1, 3]), ('EM', 760, 1650, [2])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=5, bg='hall', cast=[('D', 330, 1650)], walk={'EM': (1000, 760, 4)}, fx=lambda f, t, lt: rec(f, t, lt, False) if lt > 4 else None, cam=(540, 1150, 1.05, 1.1)),
    dict(u=8, bg='bedroom', cast=[('D', 300, 1650, [6]), ('EM', 760, 1650, [5, 7])], fx=lambda f, t, lt: rec(f, t, lt, False), cam=(540, 1150, 1.05, 1.12)),
    dict(u=9, bg='bedroom', k=(0.5, 0.5, 0.6), cast=[('D', 380, 1650), ('EM', 700, 1650)], cam=(540, 1150, 1.1, 1.3)),
    dict(u=10, bg='void', fx=wave_, cam=(540, 960, 1.0, 1.2)),
    dict(u=13, bg='bedroom', k=(0.5, 0.5, 0.6), cast=[('D', 300, 1650, [11]), ('EM', 760, 1650, [10, 12])], fx=lambda f, t, lt: rec(f, t, lt, False), cam=(540, 1150, 1.1, 1.15)),
    dict(u=None, bg='bedroom', k=(0.3, 0.3, 0.45), fx=clock, cam=(540, 1100, 1.0, 1.6)),
]
def stage(t): return run(SC, t)
STING1 = S(9) + 0.1
STING2 = S(13) + 1.0
TENSE0 = S(8)
FLICK = lambda t: S(8) < t < E(9) or t > S(13)
SFX = [('ding', S(8) + 3.0), ('breath', S(9) - 1.6), ('tap', S(13) + 0.8)]
