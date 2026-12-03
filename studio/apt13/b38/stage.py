EPNO, TITLE = 38, 'Duvar'
exec(open('/home/claude/apt13/sc.py').read())
GHOST = dict(ALI, rim=(220, 230, 255), col=(150, 150, 170))
MEH = dict(KIR, rim=(255, 220, 180), col=(60, 50, 44))
def wallc(f, t, lt, crack=0.0):
    corridor(f, t, lt); d = ImageDraw.Draw(f); d.rectangle([60, 330, 220, 1650], fill=(110, 50, 36))
    if crack > 0:
        rng_ = random.Random(4)
        for _ in range(int(30 * crack)):
            x = rng_.randint(60, 220); y = rng_.randint(330, 1650); d.line([(x, y), (x + rng_.randint(-60, 60), y + rng_.randint(-90, 90))], fill=(255, 250, 230), width=4)
        glow(f, 140, 990, (255, 250, 230), 400, int(150 * crack))
def reunion(f, t, lt):
    corridor(f, t, lt); glow(f, 540, 1300, (255, 240, 210), 500, 90)
    put(f, spr('man', 820, **MEH), 600, 1720); put(f, spr('child', 420, **GHOST, larm='raise', rarm='raise'), 690, 1700, alpha=0.8)
SC = [
    dict(u=3, bg='void', pre=lambda f, t, lt: wallc(f, t, lt), cast=[('H', 380, 1800, [1]), ('D', 560, 1800, [2]), ('EM', 760, 1800), ('KX', 960, 1850)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=5, bg='void', pre=lambda f, t, lt: wallc(f, t, lt), cast=[('D', 400, 1800, [], dict(rarm='raise'))], cam=(260, 1100, 1.2, 1.4)),
    dict(u=6, bg='void', pre=lambda f, t, lt: wallc(f, t, lt, 0.3), cam=(140, 1000, 1.4, 1.7)),
    dict(u=8, bg='void', pre=lambda f, t, lt: wallc(f, t, lt, min(1, 0.3 + lt / 3)), cast=[('K', 300, 1800, [], dict(rim=(255, 250, 230))), ('E', 600, 1800, [7])], cam=(400, 1150, 1.0, 1.15)),
    dict(u=9, bg='void', pre=lambda f, t, lt: (corridor(f, t, lt), put(f, spr('man', 800, **MEH), 640 + 200 * ease(lt / 4), 1800, alpha=ease(lt / 3))), cast=[('KX', 640, 1800)], cam=(640, 1150, 1.05, 1.2)),
    dict(u=11, bg='void', pre=lambda f, t, lt: (corridor(f, t, lt), glow(f, 540, 1200, (255, 220, 160), 300, 80), ImageDraw.Draw(f).polygon([(470, 1800), (610, 1800), (900, 1920), (760, 1920)], fill=(12, 8, 6))), cast=[('E', 420, 1800), ('K', 560, 1800, [10]), ('A', 700, 1800), ('D', 260, 1800)], cam=(540, 1150, 1.05, 1.15)),
    dict(u=None, bg='void', fx=reunion, cam=(640, 1250, 1.1, 1.5)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 0.1
STING2 = S(8) + 0.5
TENSE0 = S(3)
FLICK = lambda t: S(5) < t < S(9)
SFX = [('knock', S(3) + 1.5), ('knock', S(3) + 3.0), ('knock', S(3) + 4.8), ('knock', S(3) + 7.6), ('creak', S(6) + 0.5)]
