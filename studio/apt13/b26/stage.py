EPNO, TITLE = 26, "Saadet'in Sırrı"
exec(open('/home/claude/apt13/sc.py').read())
def flash(f, t, lt):
    corridor(f, t, lt, fire=1.0); put(f, spr('woman', 640, **dict(SAA, rim=(255, 160, 90), col=(40, 30, 24))), 540, 1500, alpha=0.8)
def knock3(f, t, lt):
    corridor(f, t, lt, fire=0.8); glow(f, 140, 1000, (255, 80, 40), 220, int(60 + 80 * (int(lt * 1.3) % 2)))
def key(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(24, 18, 14)); glow(f, 540, 1000, (255, 210, 150), 300, 90); d = ImageDraw.Draw(f)
    d.line([(540, 300), (540, 880)], fill=(170, 150, 110), width=5); d.ellipse([490, 880, 590, 980], outline=(80, 70, 56), width=18); d.rectangle([528, 980, 552, 1200], fill=(80, 70, 56)); d.rectangle([552, 1140, 600, 1165], fill=(80, 70, 56)); d.rectangle([552, 1180, 590, 1200], fill=(80, 70, 56))
SC = [
    dict(u=1, bg='hall', cast=[('E', 300, 1650), ('D', 520, 1650)], walk={'S': (1100, 800, 4)}, cam=(540, 1150, 1.0, 1.1)),
    dict(u=3, bg='living', k=(0.7, 0.65, 0.6), cast=[('E', 260, 1600, [1]), ('D', 470, 1600), ('S', 820, 1600, [2])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=4, bg='void', fx=lambda f, t, lt: corridor(f, t, lt, fire=ease(lt / 4)), cam=(540, 1000, 1.0, 1.2)),
    dict(u=6, bg='void', fx=flash, cam=(540, 1100, 1.0, 1.15)),
    dict(u=8, bg='void', fx=knock3, cam=(200, 1000, 1.2, 1.6)),
    dict(u=11, bg='living', k=(0.55, 0.5, 0.5), cast=[('E', 260, 1600, [9]), ('D', 470, 1600, [5]), ('S', 820, 1600, [10])], cam=(540, 1150, 1.1, 1.2)),
    dict(u=None, bg='void', fx=key, cam=(540, 1000, 1.0, 1.5)),
]
def stage(t): return run(SC, t)
STING1 = S(3) + 1.0
STING2 = S(7) + 5.0
TENSE0 = S(3)
FLICK = lambda t: S(3) < t < S(8)
SFX = [('fire', S(3), S(8)), ('knock', S(7) + 3.5), ('knock', S(7) + 4.1), ('knock', S(7) + 4.7)]
