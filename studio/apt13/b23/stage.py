EPNO, TITLE = 23, 'Dönen Kerem'
exec(open('/home/claude/apt13/sc.py').read())
SUN = dict(rim=(255, 180, 110), light=(0.9, -0.4))
def sunlight(f, t, lt):
    lay = Image.new('RGBA', (W, H)); ImageDraw.Draw(lay).polygon([(1080, 300), (1080, 900), (0, 1900), (0, 1500)], fill=(255, 170, 90, 40)); f.alpha_composite(lay)
def shadows(f, t, lt):
    sunlight(f, t, lt); d = ImageDraw.Draw(f)
    for x in (250, 500): d.polygon([(x - 40, 1610), (x + 40, 1610), (x - 300, 1900), (x - 420, 1900)], fill=(20, 14, 12))
KS = dict(KERX, rim=(255, 180, 110))
SC = [
    dict(u=1, bg='door_in', k=(0.6, 0.6, 0.7), cast=[('E', 260, 1700)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=5, bg='door_in', cast=[('E', 260, 1700, [1, 3]), ('KX', 680, 1650, [2, 4])], cam=(500, 1150, 1.05, 1.15)),
    dict(u=6, bg='kitchen_night', fx=sunlight, cast=[('E', 540, 1600)], cam=(540, 1100, 1.0, 1.1)),
    dict(u=8, bg='living', pre=shadows, cast=[('D', 250, 1610, [6], dict(SUN)), ('E', 500, 1610, [], dict(SUN)), ('KX', 820, 1610, [], dict(KS))], cam=(540, 1200, 1.0, 1.1)),
    dict(u=9, bg='living', pre=shadows, cast=[('D', 250, 1610, [], dict(SUN)), ('E', 500, 1610, [], dict(SUN)), ('KX', 820, 1610, [], dict(KS))], cam=(620, 1650, 1.4, 1.8)),
    dict(u=11, bg='living', pre=shadows, cast=[('D', 250, 1610, [9], dict(SUN)), ('E', 500, 1610, [], dict(SUN)), ('KX', 820, 1610, [10], dict(KS))], cam=(540, 1200, 1.1, 1.15)),
    dict(u=None, bg='living', pre=shadows, cast=[('KX', 820, 1610, [], dict(KS))], cam=(820, 900, 1.3, 2.2)),
]
def stage(t): return run(SC, t)
STING1 = S(8) + 1.0
STING2 = S(11) + 3.0
TENSE0 = S(7)
FLICK = lambda t: t > S(11)
SFX = [('creak', 1.2), ('breath', S(9) - 1.6)]
