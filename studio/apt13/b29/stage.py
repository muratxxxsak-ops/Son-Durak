EPNO, TITLE = 29, "Hüsnü'nün İtirafı"
exec(open('/home/claude/apt13/sc.py').read())
def photo2(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(26, 18, 14)); glow(f, 540, 900, (255, 160, 90), 420, 70); d = ImageDraw.Draw(f)
    d.rectangle([240, 520, 840, 1300], fill=(232, 222, 196)); d.rectangle([280, 560, 800, 1200], fill=(140, 126, 104))
    for x in (440, 640): put(f, spr('man', 520, rim=(240, 220, 180), light=(0, -1), col=(44, 38, 32)), x, 1190)
    d.text((540, 1250), 'Mehmet · Hüsnü · 1985', font=F('serif', 34), fill=(70, 50, 40), anchor='mm')
SC = [
    dict(u=1, bg='boiler', cast=[('H', 600, 1620)], walk={'E': (-60, 250, 5)}, cam=(480, 1150, 1.0, 1.1)),
    dict(u=5, bg='boiler', cast=[('E', 250, 1600, [1, 3]), ('H', 600, 1620, [2, 4])], cam=(430, 1150, 1.05, 1.15)),
    dict(u=6, bg='void', fx=photo2, cam=(540, 900, 1.0, 1.25)),
    dict(u=8, bg='void', pre=lambda f, t, lt: corridor(f, t, lt, fire=0.8), cam=(540, 1000, 1.0, 1.2)),
    dict(u=None, bg='boiler', k=(0.7, 0.6, 0.55), cast=[('E', 250, 1600, [8, 10]), ('H', 600, 1620, [9, 11])], cam=(430, 1100, 1.1, 1.35)),
]
def stage(t): return run(SC, t)
STING1 = S(2) + 0.3
STING2 = S(11) + 3.0
TENSE0 = S(6)
FLICK = lambda t: S(6) < t < S(8)
SFX = [('fire', 0, E(LAST)), ('knock', S(6) + 7.0), ('knock', S(6) + 7.5), ('knock', S(6) + 8.0)]
