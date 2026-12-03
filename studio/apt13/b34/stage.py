EPNO, TITLE = 34, "Kiracı'nın Yüzü"
exec(open('/home/claude/apt13/sc.py').read())
MEH = dict(KIR, rim=(255, 170, 110), col=(30, 22, 18))
def room(f, t, lt): apt87(f, t, lt); glow(f, 540, 900, (255, 120, 50), 500, 80)
SC = [
    dict(u=2, bg='void', pre=room, cast=[('KI', 760, 1650, [], dict(MEH)), ('D', 260, 1700, [1], dict(rim=(255, 140, 80)))], walk={'D': (-60, 260, 4)}, cam=(540, 1150, 1.0, 1.1)),
    dict(u=3, bg='void', pre=room, cast=[('KI', 760, 1650, [], dict(MEH))], cam=(760, 900, 1.3, 1.9)),
    dict(u=9, bg='void', pre=room, cast=[('KI', 760, 1650, [3, 5, 8], dict(MEH)), ('D', 300, 1700, [4, 6, 9], dict(rim=(255, 140, 80)))], cam=(540, 1150, 1.05, 1.15)),
    dict(u=10, bg='void', pre=room, cast=[('KI', 760, 1800, [], dict(MEH, legpose=((-4, 20), (-5, 18), (4, 20), (5, 18))))], cam=(700, 1300, 1.2, 1.4)),
    dict(u=None, bg='void', pre=room, cast=[('KI', 760, 1650, [12], dict(MEH)), ('D', 300, 1700, [], dict(rim=(255, 140, 80))), ('H', 520, 1680, [11])], cam=(540, 1150, 1.05, 1.2)),
]
def stage(t): return run(SC, t)
STING1 = S(2) + 0.3
STING2 = E(LAST) - 2.0
TENSE0 = S(1)
FLICK = lambda t: True
SFX = [('fire', 0, E(LAST)), ('breath', S(7) + 0.5)]
