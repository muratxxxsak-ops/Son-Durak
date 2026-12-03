EPNO, TITLE = 32, "Merdivenle 13'e"
exec(open('/home/claude/apt13/sc.py').read())
def steps(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(8, 6, 6))
    for i in range(7): d.rectangle([200 + i * 40, 1500 - i * 110, 900, 1500 - i * 110 + 26], fill=(70, 62, 56))
    d.line([(0, 1800), (900, 700)], fill=(200, 30, 30), width=5); particles(f, t, ASH, (190, 190, 190), up=True, n=40, speed=12)
def brick(f, t, lt, fall=0.0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(8, 6, 6))
    if fall > 0: corridor(f, t, lt, fire=1.0); d = ImageDraw.Draw(f)
    if fall < 1:
        a = int(255 * (1 - fall))
        lay = Image.new('RGBA', (W, H)); ld = ImageDraw.Draw(lay); ld.rectangle([300, 500, 780, 1500], fill=(120, 50, 36, a))
        for r in range(14):
            for c in range(5): ld.rectangle([300 + c * 96 + (r % 2) * 48, 500 + r * 72 + fall * 400 * ((c + r) % 3), 300 + c * 96 + (r % 2) * 48 + 90, 500 + r * 72 + 66 + fall * 400 * ((c + r) % 3)], outline=(60, 24, 18, a), width=4)
        ld.ellipse([525, 980, 555, 1010], fill=(10, 6, 6, a)); f.alpha_composite(lay)
    glow(f, 540, 1000, (255, 140, 60), 420, 90)
SC = [
    dict(u=2, bg='void', pre=steps, cast=[('H', 520, 1500, [], dict(rim=(255, 200, 120))), ('D', 360, 1650, []), ('EM', 200, 1800, [1])], cam=(540, 1200, 1.0, 1.1)),
    dict(u=4, bg='void', pre=steps, cast=[('H', 700, 1280, [], dict(rim=(255, 200, 120))), ('D', 540, 1420, [3]), ('EM', 380, 1560)], cam=(560, 1100, 1.05, 1.15)),
    dict(u=9, bg='void', pre=lambda f, t, lt: brick(f, t, lt), cast=[('H', 760, 1900, [5, 7], dict(rim=(255, 140, 80))), ('D', 220, 1900, [8], dict(rim=(255, 140, 80)))], cam=(540, 1100, 1.0, 1.15)),
    dict(u=10, bg='void', pre=lambda f, t, lt: brick(f, t, lt, ease(lt / 3)), cam=(540, 1000, 1.0, 1.2)),
    dict(u=None, bg='void', pre=lambda f, t, lt: corridor(f, t, lt, fire=1.0), cast=[('EM', 760, 1900, [10], dict(rim=(255, 140, 80))), ('D', 300, 1900, [], dict(rim=(255, 140, 80)))], cam=(540, 1050, 1.0, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(4) + 0.5
STING2 = S(9) + 1.5
TENSE0 = S(2)
FLICK = lambda t: t > S(9)
SFX = [('creak', S(2) + 1.0), ('fire', S(9), E(LAST))]
