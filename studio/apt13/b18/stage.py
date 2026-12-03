EPNO, TITLE = 18, 'Kazan Dairesi'
exec(open('/home/claude/apt13/sc.py').read())
def tin(f, t, lt, photo=True):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(30, 18, 12)); glow(f, 540, 960, (255, 120, 50), 500, 80); d = ImageDraw.Draw(f)
    d.rectangle([220, 900, 860, 1400], fill=(90, 80, 70), outline=(50, 40, 34), width=10)
    d.rectangle([300, 1050, 620, 1110], fill=(40, 30, 26)); d.ellipse([560, 1010, 700, 1150], outline=(40, 30, 26), width=26)
    d.rectangle([330, 1170, 560, 1230], fill=(226, 214, 180)); d.text((445, 1200), '1301', font=F('bold', 40), fill=(60, 30, 20), anchor='mm')
    if photo:
        d.rectangle([600, 1180, 820, 1370], fill=(230, 220, 190)); d.rectangle([615, 1195, 805, 1340], fill=(130, 118, 100))
        for x in (670, 750): put(f, spr('man', 130, rim=(230, 210, 170), light=(0, -1), col=(40, 34, 30)), x, 1330)
    glow(f, 445, 1080, (255, 140, 60), 160, int(60 + 40 * math.sin(t * 3)))
SC = [
    dict(u=1, bg='boiler', k=(0.6, 0.55, 0.5), cam=(540, 1100, 1.0, 1.1)),
    dict(u=3, bg='boiler', cast=[('D', 300, 1620, [2]), ('EM', 720, 1620, [1])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=4, bg='boiler', cam=(200, 500, 1.6, 2.0)),
    dict(u=5, bg='boiler', cast=[('D', 300, 1620), ('EM', 720, 1620, [4], dict(rarm='forward'))], cam=(600, 1150, 1.08, 1.12)),
    dict(u=8, bg='void', fx=tin, cam=(540, 1150, 1.0, 1.4)),
    dict(u=9, bg='boiler', k=(0.5, 0.45, 0.45), cast=[('D', 400, 1620), ('EM', 700, 1620), ('H', 120, 1620, [8])], cam=(400, 1150, 1.05, 1.1)),
    dict(u=10, bg='boiler', k=(0.5, 0.45, 0.45), cast=[('H', 300, 1620)], fx=lambda f, t, lt: glow(f, 360, 1200, (255, 220, 140), 120, 150), cam=(300, 1100, 1.2, 1.5)),
    dict(u=None, bg='boiler', k=(0.5, 0.45, 0.45), cast=[('D', 520, 1620, [11]), ('EM', 800, 1620), ('H', 250, 1620, [10, 12])], cam=(420, 1150, 1.08, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 2.0
STING2 = S(8) + 0.1
TENSE0 = S(4)
FLICK = lambda t: S(8) < t < S(10)
SFX = [('fire', 0, E(LAST)), ('creak', S(4) + 1.5), ('creak', S(9) - 0.4)]
