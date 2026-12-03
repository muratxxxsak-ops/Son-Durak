EPNO, TITLE = 36, "Elif'in Seçimi"
exec(open('/home/claude/apt13/sc.py').read())
def ind(f, t, lt): indicator(f, '12', (255, 140, 70)); doors(f, ease(lt / 4), t)
def heart(f, t, lt): glow(f, 760, 1250, (255, 200, 150), 140, int(100 * ease(lt / 3)))
SC = [
    dict(u=1, bg='living', k=(0.4, 0.42, 0.55), cast=[('E', 300, 1600), ('A', 420, 1600), ('KX', 780, 1600)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=8, bg='living', k=(0.4, 0.42, 0.55), cast=[('E', 300, 1600, [2, 5, 7]), ('KX', 780, 1600, [1, 3, 6])], cam=(540, 1150, 1.05, 1.15)),
    dict(u=9, bg='living', k=(0.4, 0.42, 0.55), pre=heart, cast=[('KX', 760, 1600, [], dict(rarm='raise'))], cam=(760, 1150, 1.3, 1.7)),
    dict(u=11, bg='living', k=(0.4, 0.42, 0.55), cast=[('E', 300, 1600, [9]), ('KX', 780, 1600, [10], dict(rarm='raise'))], cam=(540, 1150, 1.1, 1.15)),
    dict(u=None, bg='hall_night', pre=ind, cast=[('E', 420, 1700), ('A', 500, 1700), ('KX', 680, 1700)], cam=(540, 1100, 1.0, 1.25)),
]
def stage(t): return run(SC, t)
STING1 = S(1) + 0.3
STING2 = E(LAST) - 1.0
TENSE0 = S(8)
FLICK = lambda t: t > S(11)
SFX = [('ding', S(11) + 2.0), ('breath', S(8) - 1.6)]
