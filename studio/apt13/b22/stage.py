EPNO, TITLE = 22, 'Kapı 1301'
exec(open('/home/claude/apt13/sc.py').read())
def shade(f, t, lt, x=820, k=1.0):
    put(f, spr('man', 800, **KIR), x, 1650, alpha=0.4 + 0.5 * k)
SC = [
    dict(u=2, bg='void', pre=lambda f, t, lt: apt87(f, t, lt), cast=[('K', 300, 1700, [1], dict(rim=(220, 180, 130)))], cam=(540, 1100, 1.0, 1.15)),
    dict(u=3, bg='void', pre=lambda f, t, lt: apt87(f, t, lt, ease(lt / 3)), cast=[('K', 300, 1700, [], dict(rim=(220, 180, 130)))], cam=(540, 1100, 1.0, 1.1)),
    dict(u=5, bg='void', pre=lambda f, t, lt: apt87(f, t, lt, 1.0), cam=(540, 1060, 2.0, 2.6)),
    dict(u=6, bg='void', pre=lambda f, t, lt: (apt87(f, t, lt, 1.0), shade(f, t, lt, 820, ease(lt / 4))), cast=[('K', 300, 1700, [], dict(rim=(220, 180, 130)))], cam=(540, 1100, 1.0, 1.1)),
    dict(u=10, bg='void', pre=lambda f, t, lt: (apt87(f, t, lt, 1.0), shade(f, t, lt, 820)), cast=[('K', 300, 1700, [6, 8], dict(rim=(220, 180, 130)))], cam=(540, 1100, 1.05, 1.15)),
    dict(u=11, bg='void', pre=lambda f, t, lt: (apt87(f, t, lt, 1.0), shade(f, t, lt, 820 - 500 * ease(lt / 8))), cast=[('K', 300, 1700, [], dict(rim=(220, 180, 130)))], cam=(400, 1100, 1.1, 1.4)),
    dict(u=None, bg='void', fx=lambda f, t, lt: corridor(f, t, lt, '1301', max(0, 1 - lt / 2)), cam=(160, 1000, 1.8, 1.2)),
]
def stage(t): return run(SC, t)
STING1 = S(2) + 4.0
STING2 = S(10) + 4.0
TENSE0 = S(2)
FLICK = lambda t: S(5) < t < E(LAST)
SFX = [('creak', 0.8), ('breath', S(4) - 1.6), ('knock', S(11) + 0.4)]
