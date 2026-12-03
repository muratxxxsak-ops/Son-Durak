EPNO, TITLE = 27, 'Kiracı Konuşur'
exec(open('/home/claude/apt13/sc.py').read())
def warm(f, t, lt): glow(f, 300, 1100, (255, 90, 50), 360, int(50 + 40 * math.sin(t * 2)))
def wallface(f, t, lt):
    warm(f, t, lt); put(f, spr('man', 900, **KIR), 200, 1700, alpha=0.25 + 0.15 * math.sin(t * 1.5))
SC = [
    dict(u=1, bg='bedroom', k=(0.35, 0.38, 0.5), cast=[('E', 300, 1650)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=2, bg='bedroom', k=(0.35, 0.38, 0.5), pre=warm, cast=[('E', 300, 1650)], cam=(320, 1100, 1.1, 1.5)),
    dict(u=11, bg='bedroom', k=(0.3, 0.32, 0.45), pre=wallface, cast=[('E', 560, 1650, [3, 5, 7, 9])], cam=(420, 1150, 1.05, 1.25)),
    dict(u=12, bg='living', k=(0.35, 0.38, 0.5), walk={'E': (100, 500, 4)}, cast=[('E', 500, 1600)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=None, bg='kids_room', k=(0.35, 0.38, 0.5), cast=[('E', 300, 1650), ('A', 700, 1620, [12])], cam=(540, 1200, 1.05, 1.2)),
]
def stage(t): return run(SC, t)
STING1 = S(2) + 0.3
STING2 = S(11) + 2.0
TENSE0 = S(1)
FLICK = lambda t: S(1) < t < S(11)
SFX = [('breath', S(2) - 1.6), ('creak', S(11) + 1.2)]
