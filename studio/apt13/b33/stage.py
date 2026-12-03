EPNO, TITLE = 33, '1987 Gecesi'
exec(open('/home/claude/apt13/sc.py').read())
def ghosts(f, t, lt):
    corridor(f, t, lt, fire=1.0)
    for i, (k, h, x0, x1, c) in enumerate([('woman', 600, 800, 300, SAA), ('man', 700, 300, 900, KEREM), ('woman', 560, 950, 150, ELIF)]):
        p = ((lt / 4 + i * 0.33) % 1); put(f, spr(k, h, **dict(c, rim=(255, 170, 100), col=(70, 60, 54))), x0 + (x1 - x0) * p, 1700, alpha=0.45)
def saadet(f, t, lt):
    corridor(f, t, lt, fire=1.0); put(f, spr('woman', 500, **dict(SAA, rim=(255, 170, 100), col=(70, 60, 54)), larm='forward', rarm='forward'), 540 + 6 * math.sin(t * 20), 1360, alpha=0.7)
def search(f, t, lt):
    apt87(f, t, lt); glow(f, 540, 900, (255, 120, 50), 500, 90); put(f, spr('man', 820, **KIR), 300 + 400 * (0.5 + 0.5 * math.sin(lt * 0.8)), 1640, alpha=0.8)
def hand(f, t, lt):
    corridor(f, t, lt, '1302', 0.15, fire=1.0); d = ImageDraw.Draw(f)
    d.ellipse([270, 1450, 330, 1490], fill=(200, 170, 150)); d.rectangle([180, 1455, 285, 1485], fill=(60, 60, 90))
    d.rectangle([350, 1420, 430, 1470], fill=(170, 30, 26)); d.ellipse([355, 1460, 380, 1485], fill=(20, 20, 20)); d.ellipse([400, 1460, 425, 1485], fill=(20, 20, 20))
SC = [
    dict(u=1, bg='void', fx=lambda f, t, lt: corridor(f, t, lt, fire=1.0), cam=(540, 1000, 1.0, 1.15)),
    dict(u=4, bg='void', pre=ghosts, cast=[('EM', 820, 1900, [2], dict(rim=(255, 140, 80))), ('H', 260, 1900, [3])], cam=(540, 1100, 1.0, 1.1)),
    dict(u=7, bg='void', pre=saadet, cast=[('D', 260, 1900, [5], dict(rim=(255, 140, 80))), ('H', 820, 1900, [6])], cam=(540, 1150, 1.0, 1.1)),
    dict(u=10, bg='void', fx=search, cam=(540, 1100, 1.0, 1.15)),
    dict(u=11, bg='void', fx=lambda f, t, lt: corridor(f, t, lt, '1302', 0.15, fire=1.0), cam=(300, 1300, 1.2, 1.4)),
    dict(u=None, bg='void', fx=hand, cam=(330, 1450, 1.6, 2.4)),
]
def stage(t): return run(SC, t)
STING1 = S(7) + 0.2
STING2 = S(11) + 2.5
TENSE0 = S(0)
FLICK = lambda t: True
SFX = [('fire', 0, E(LAST)), ('breath', S(11) - 1.6)]
