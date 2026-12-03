EPNO, TITLE = 21, 'Kül Koridoru'
exec(open('/home/claude/apt13/sc.py').read())
def shoes(f, t, lt):
    corridor(f, t, lt); d = ImageDraw.Draw(f)
    for x, y, s in [(150, 1640, 1.0), (300, 1500, 0.7), (900, 1640, 1.0), (790, 1500, 0.7)]:
        d.ellipse([x - 40 * s, y - 14 * s, x + 10 * s, y + 10 * s], fill=(20, 16, 14)); d.ellipse([x + 14 * s, y - 14 * s, x + 64 * s, y + 10 * s], fill=(20, 16, 14))
def ghost_run(f, t, lt):
    corridor(f, t, lt); k = ease(lt / 4); put(f, spr('woman', 640, **dict(SAA, rim=(240, 220, 200), col=(90, 80, 70))), 540 + 300 * (1 - k) - 400 * k, 1500 + 200 * k, alpha=0.6)
def knock(f, t, lt):
    corridor(f, t, lt, fire=0.6); x = 140; glow(f, x, 1000, (255, 80, 40), 200, int(60 + 60 * (int(lt * 1.2) % 2)))
SC = [
    dict(u=1, bg='void', pre=lambda f, t, lt: corridor(f, t, lt), cast=[('K', 540, 1900, [], dict(rim=(200, 160, 120)))], cam=(540, 1050, 1.0, 1.15)),
    dict(u=2, bg='void', pre=lambda f, t, lt: corridor(f, t, lt), cast=[('K', 540, 1900, [1], dict(rim=(200, 160, 120)))], cam=(540, 1050, 1.1, 1.15)),
    dict(u=3, bg='void', fx=lambda f, t, lt: corridor(f, t, lt), cam=(540, 1000, 1.0, 1.4)),
    dict(u=5, bg='void', pre=shoes, cast=[('K', 540, 1900, [4], dict(rim=(200, 160, 120)))], cam=(540, 1350, 1.05, 1.3)),
    dict(u=8, bg='void', pre=ghost_run, cast=[('K', 760, 1900, [6], dict(rim=(200, 160, 120)))], cam=(540, 1150, 1.0, 1.1)),
    dict(u=10, bg='void', fx=knock, cam=(200, 1000, 1.3, 1.7)),
    dict(u=None, bg='void', fx=lambda f, t, lt: corridor(f, t, lt, '1301', ease(lt / 5)), cam=(160, 1000, 1.2, 1.8)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 0.4
STING2 = S(9) - 0.5
TENSE0 = S(2)
FLICK = lambda t: S(5) < t < E(LAST)
SFX = [('ding', 0.5), ('fire', 0, E(LAST)), ('knock', S(8) + 6.2), ('knock', S(8) + 6.8), ('knock', S(8) + 7.4), ('creak', S(10) + 1.5)]
