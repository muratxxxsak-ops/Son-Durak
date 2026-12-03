EPNO, TITLE = 20, 'Asansör'
exec(open('/home/claude/apt13/sc.py').read())
def blank(f, t, lt):
    d = ImageDraw.Draw(f); x, y = 470, 300; d.ellipse([x - 30, y - 40, x + 30, y + 40], fill=(180 + int(70 * math.sin(t * 9)), 20, 20)); glow(f, x, y, (255, 40, 30), 160, 120)
def ind(f, t, lt):
    n = '12' if lt < 4 else '13'; indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (3.6 < lt < 4.4))
    if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
SC = [
    dict(u=1, bg='living', k=(0.6, 0.6, 0.7), cast=[('K', 760, 1600)], cam=(700, 1150, 1.05, 1.2)),
    dict(u=4, bg='living', k=(0.6, 0.6, 0.7), cast=[('K', 720, 1600, [1, 3]), ('E', 320, 1600, [2])], cam=(540, 1150, 1.08, 1.15)),
    dict(u=5, bg='living', k=(0.35, 0.38, 0.5), cast=[('E', 300, 1600, [], dict(head_dx=1)), ('K', 760, 1600, [], dict(rarm='forward'))], cam=(540, 1150, 1.05, 1.1)),
    dict(u=7, bg='kids_room', k=(0.35, 0.38, 0.5), cast=[('A', 360, 1600, [5]), ('K', 760, 1600, [6])], cam=(560, 1150, 1.05, 1.15)),
    dict(u=8, bg='hall_night', pre=lambda f, t, lt: (indicator(f, '12', (255, 140, 70)), doors(f, 1.0, t)), walk={'K': (900, 540, 5)}, cast=[('K', 540, 1500)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=10, bg='panel', fx=blank, cam=(500, 330, 1.4, 2.4)),
    dict(u=11, bg='hall_night', fx=ind, cam=(540, 500, 1.3, 1.7)),
    dict(u=None, bg='void', pre=lambda f, t, lt: corridor(f, t, lt), cast=[('K', 540, 1900, [], dict(rim=(200, 160, 120)))], cam=(540, 1050, 1.0, 1.35)),
]
def stage(t): return run(SC, t)
STING1 = S(9) + 1.0
STING2 = S(11) + 0.2
TENSE0 = S(4)
FLICK = lambda t: t > S(9)
SFX = [('ding', S(7) + 0.5), ('motor', S(9), S(10) + 2.0), ('ding', S(10) + 3.5)]
