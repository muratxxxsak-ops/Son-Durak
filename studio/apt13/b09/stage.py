EPNO, TITLE = 9, 'Boş Düğme'
exec(open('/home/claude/apt13/sc.py').read())
def blank(f, t, lt, on=False):
    d = ImageDraw.Draw(f); x, y = 470, 300
    d.ellipse([x - 30, y - 40, x + 30, y + 40], fill=((180 + int(70 * math.sin(t * 9))) if on else 60, 20 if on else 54, 20 if on else 50))
    if on: glow(f, x, y, (255, 40, 30), 160, 120)
def ind(f, t, lt):
    n = '12' if lt < 4 else '13'; indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (3.6 < lt < 4.2))
    if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
SC = [
    dict(u=1, bg='kids_room', k=(0.35, 0.38, 0.5), cam=(540, 1150, 1.0, 1.15)),
    dict(u=3, bg='hall_night', cast=[('E', 300, 1700, [1]), ('D', 760, 1700, [2])], cam=(540, 1150, 1.05, 1.1)),
    dict(u=4, bg='hall_night', pre=lambda f, t, lt: (indicator(f, '12', (255, 140, 70)), doors(f, 1.0, t)), cast=[('A', 540, 1500)], cam=(540, 1100, 1.0, 1.2)),
    dict(u=5, bg='panel', fx=lambda f, t, lt: blank(f, t, lt), cam=(500, 330, 1.2, 2.2)),
    dict(u=7, bg='hall_night', pre=lambda f, t, lt: (indicator(f, '12', (255, 140, 70)), doors(f, 1.0, t)), cast=[('A', 540, 1500, [6]), ('E', 200, 1750, [5])], cam=(460, 1150, 1.1, 1.15)),
    dict(u=8, bg='panel', fx=lambda f, t, lt: blank(f, t, lt, True), cam=(500, 330, 1.6, 2.4)),
    dict(u=9, bg='hall_night', fx=lambda f, t, lt: (indicator(f, '12', (255, 140, 70)), doors(f, max(0.05, 1 - lt / 4), t)), cast=[('D', 820, 1750, [8])], cam=(540, 1100, 1.05, 1.15)),
    dict(u=10, bg='hall_night', pre=lambda f, t, lt: (indicator(f, '12', (255, 140, 70)), doors(f, max(0, 0.3 - lt / 12), t)), cast=[('E', 420, 1700, [], dict(rarm='forward')), ('A', 260, 1700)], cam=(540, 1100, 1.1, 1.2)),
    dict(u=11, bg='hall_night', fx=ind, cam=(540, 500, 1.2, 1.7)),
    dict(u=None, bg='hall_night', k=(0.5, 0.45, 0.5), fx=lambda f, t, lt: indicator(f, '13', (255, 40, 30), int(t * 3) % 3 != 0), cast=[('E', 380, 1700), ('A', 640, 1700, [11, 13])], cam=(540, 1100, 1.1, 1.4)),
]
def stage(t): return run(SC, t)
STING1 = S(7) + 0.5
STING2 = S(10) + 3.0
TENSE0 = S(3)
FLICK = lambda t: S(7) < t < E(LAST)
SFX = [('ding', S(3) + 0.3), ('motor', S(10), S(11)), ('breath', S(12) - 1.6)]
