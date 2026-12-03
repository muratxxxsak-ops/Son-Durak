EPNO, TITLE = 25, 'Ali Korkmuyor'
exec(open('/home/claude/apt13/sc.py').read())
def bedlight(f, t, lt): glow(f, 760, 1300, (200, 210, 255), 300, 50)
def coldwall(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(24, 30, 44))
    for i in range(18): d.line([(60 * i, 0), (60 * i + 200, H)], fill=(40, 50, 70), width=2)
    glow(f, 540, 900, (180, 220, 255), 400, int(50 + 30 * math.sin(t * 2)))
    put(f, spr('man', 700, **dict(KEREM, rim=(170, 200, 255), col=(30, 36, 50))), 540, 1450, alpha=0.25 + 0.2 * ease(lt / 4))
SC = [
    dict(u=1, bg='kids_room', k=(0.35, 0.38, 0.5), cast=[('D', 300, 1650)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=2, bg='kids_room', k=(0.35, 0.38, 0.5), pre=bedlight, cast=[('KX', 760, 1600)], cam=(700, 1150, 1.05, 1.25)),
    dict(u=5, bg='kids_room', k=(0.35, 0.38, 0.5), pre=bedlight, cast=[('D', 280, 1650, [2, 4]), ('KX', 760, 1600, [3])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=6, bg='kids_room', k=(0.35, 0.38, 0.5), cast=[('D', 280, 1650)], walk={'KX': (760, 1150, 5)}, cam=(540, 1150, 1.05, 1.1)),
    dict(u=11, bg='kids_room', k=(0.35, 0.38, 0.5), cast=[('D', 330, 1650, [7, 9]), ('A', 700, 1620, [6, 8, 10])], cam=(520, 1250, 1.1, 1.25)),
    dict(u=12, bg='kids_room', k=(0.3, 0.35, 0.55), cast=[('D', 400, 1650, [], dict(rarm='raise'))], cam=(470, 900, 1.1, 1.5)),
    dict(u=None, bg='void', fx=coldwall, cam=(540, 1000, 1.0, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(6) + 0.3
STING2 = S(12) - 0.2
TENSE0 = S(1)
FLICK = lambda t: t > S(11)
SFX = [('creak', S(1) - 0.5), ('breath', S(12) - 1.6), ('tap', S(11) + 2.0)]
