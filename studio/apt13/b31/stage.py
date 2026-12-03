EPNO, TITLE = 31, 'Dört Vuruş'
exec(open('/home/claude/apt13/sc.py').read())
def lamp(f, t, lt): glow(f, 520, 1150, (255, 200, 120), 260, int(120 + 30 * math.sin(t * 7)))
SC = [
    dict(u=2, bg='door_in', k=(0.35, 0.38, 0.5), cast=[('D', 260, 1700), ('E', 480, 1700, [1])], cam=(540, 1150, 1.0, 1.15)),
    dict(u=3, bg='living', k=(0.35, 0.38, 0.5), cast=[('KX', 700, 1600)], cam=(700, 1100, 1.1, 1.5)),
    dict(u=6, bg='door_in', k=(0.35, 0.38, 0.5), cast=[('D', 260, 1700, [3, 5]), ('E', 480, 1700)], cam=(540, 1100, 1.1, 1.3)),
    dict(u=8, bg='door_in', k=(0.45, 0.42, 0.45), pre=lamp, cast=[('H', 560, 1650, [7]), ('EM', 820, 1650), ('D', 220, 1720)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=10, bg='door_in', k=(0.45, 0.42, 0.45), pre=lamp, cast=[('H', 560, 1650, [9]), ('E', 240, 1720, [8])], cam=(450, 1150, 1.05, 1.15)),
    dict(u=None, bg='living', k=(0.45, 0.42, 0.45), cast=[('KX', 760, 1600, [10, 11]), ('H', 300, 1620, [12])], cam=(540, 1150, 1.08, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(4) + 0.2
STING2 = S(11) + 0.4
TENSE0 = S(0)
FLICK = lambda t: t < S(4)
SFX = [('knock', S(0) + 1.4), ('knock', S(0) + 3.4), ('knock', S(0) + 6.6), ('knock', S(4) + 0.3)]
