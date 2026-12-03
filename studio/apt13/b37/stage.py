EPNO, TITLE = 37, "Ali'nin Arkadaşı"
exec(open('/home/claude/apt13/sc.py').read())
GHOST = dict(ALI, rim=(220, 230, 255), col=(150, 150, 170))
def truck(f, x, y, s=0.4):
    d = ImageDraw.Draw(f); d.rectangle([x - 90 * s, y - 50 * s, x + 90 * s, y], fill=(170, 30, 26)); d.rectangle([x + 20 * s, y - 90 * s, x + 90 * s, y - 50 * s], fill=(150, 26, 22))
    for wx in (-55, 55): d.ellipse([x + wx * s - 22 * s, y - 22 * s, x + wx * s + 22 * s, y + 22 * s], fill=(20, 20, 20))
def ghost(f, t, lt, x=760, a=1.0, tr=True):
    corridor(f, t, lt, '1302', 1.0); put(f, spr('child', 420, **GHOST), x, 1700, alpha=0.6 * a); glow(f, x, 1500, (200, 220, 255), 200, int(60 * a))
    if tr: truck(f, x + 40, 1560)
SC = [
    dict(u=1, bg='void', pre=lambda f, t, lt: corridor(f, t, lt), cast=[('E', 420, 1850, [], dict(rim=(200, 160, 120))), ('A', 520, 1850, [], dict(rim=(200, 160, 120))), ('KX', 720, 1850, [], dict(rim=(200, 160, 120)))], cam=(540, 1100, 1.0, 1.1)),
    dict(u=3, bg='void', pre=lambda f, t, lt: corridor(f, t, lt), cast=[('E', 420, 1850, [2], dict(rim=(200, 160, 120))), ('A', 520, 1850, [1], dict(rim=(200, 160, 120)))], cam=(480, 1300, 1.1, 1.2)),
    dict(u=4, bg='void', fx=lambda f, t, lt: ghost(f, t, lt, 300, ease(lt / 4)), cam=(300, 1300, 1.2, 1.6)),
    dict(u=7, bg='void', pre=lambda f, t, lt: ghost(f, t, lt, 700), cast=[('A', 380, 1700, [4, 6])], cam=(540, 1350, 1.2, 1.3)),
    dict(u=8, bg='void', pre=lambda f, t, lt: (ghost(f, t, lt, 640, tr=lt < 4), truck(f, 440, 1560) if lt >= 4 else None), cast=[('A', 420, 1700)], cam=(530, 1450, 1.4, 1.8)),
    dict(u=10, bg='void', pre=lambda f, t, lt: (ghost(f, t, lt, 640, tr=False), truck(f, 440, 1560)), cast=[('A', 420, 1700, [8]), ('KX', 900, 1800)], cam=(560, 1350, 1.15, 1.25)),
    dict(u=11, bg='void', pre=lambda f, t, lt: ghost(f, t, lt, 640, tr=False), cast=[('KX', 900, 1800, [10], dict(rarm='forward', larm='forward'))], cam=(760, 1300, 1.2, 1.4)),
    dict(u=None, bg='void', pre=lambda f, t, lt: ghost(f, t, lt, 640 - 120 * ease(lt / 3), tr=False), cast=[('KX', 900, 1800)], cam=(700, 1300, 1.2, 1.5)),
]
def stage(t): return run(SC, t)
STING1 = S(3) + 1.0
STING2 = S(11) - 0.5
TENSE0 = S(3)
FLICK = lambda t: False
SFX = [('ding', 0.8), ('fire', 0, E(LAST))]
