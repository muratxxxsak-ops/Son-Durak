EPNO, TITLE = 7, 'Saadet Teyze'
exec(open('/home/claude/apt13/sc.py').read())
def wall(f, t, lt):
    sign(f, 'Cuma gecesi. Saat üç.', 520, 980, 54, (40, 30, 30), 120 + 100 * ease(lt / 6))
def album(f, t, lt):
    d = ImageDraw.Draw(f); d.rounded_rectangle([220, 820, 860, 1300], 18, fill=(70, 46, 30)); d.rectangle([250, 850, 830, 1270], fill=(226, 214, 180))
    k = int(lt * 1.5) % 6
    for i in range(4):
        x = 280 + (i % 2) * 280; y = 880 + (i // 2) * 200
        d.rectangle([x, y, x + 240, y + 170], fill=(120 - 10 * k, 110 - 8 * k, 96)); 
        for j in range(3): d.ellipse([x + 40 + j * 60, y + 40, x + 80 + j * 60, y + 80], fill=(40, 32, 30))
    sign(f, str(min(12, 4 + int(lt * 1.5))), 540, 1380, 90, (255, 200, 120))
def num13(f, t, lt):
    sign(f, '13', 540, 700, 260, (255, 60, 40), min(1, lt / 2) * (200 + 55 * math.sin(t * 6)))
SC = [
    dict(u=1, bg='kids_room', cam=(470, 1000, 1.2, 1.5), fx=wall),
    dict(u=2, bg='hall', cast=[('E', 380, 1600), ('D', 700, 1600, [1])], cam=(540, 1150, 1.05, 1.1)),
    dict(u=3, bg='hall', cast=[('E', 380, 1600), ('D', 700, 1600)], walk={'S': (1100, 820, 4)}, cam=(560, 1150, 1.0, 1.15)),
    dict(u=9, bg='living', cast=[('E', 260, 1600, [4, 8]), ('D', 470, 1600, [6]), ('S', 820, 1600, [3, 5, 7])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=10, bg='living', k=(0.8, 0.7, 0.6), cam=(540, 1050, 1.0, 1.1), fx=album),
    dict(u=12, bg='living', cast=[('E', 260, 1600, [11]), ('S', 820, 1600, [10])], cam=(540, 1150, 1.1, 1.2)),
    dict(u=None, bg='living', k=(0.45, 0.4, 0.45), cast=[('S', 600, 1600, [12])], cam=(600, 1050, 1.1, 1.7), fx=lambda f, t, lt: num13(f, t, lt - 5) if lt > 5 else None),
]
def stage(t): return run(SC, t)
STING1 = S(10) + 0.2
STING2 = E(LAST) - 2.0
TENSE0 = S(9)
FLICK = lambda t: t > S(12)
SFX = [('ding', S(2) + 0.5), ('creak', S(2) + 2.0), ('tap', 0.8)]
