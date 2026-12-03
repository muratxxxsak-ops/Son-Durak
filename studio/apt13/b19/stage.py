EPNO, TITLE = 19, 'Nermin Hanım'
exec(open('/home/claude/apt13/sc.py').read())
def contracts(f, t, lt, last=False):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(22, 20, 24))
    n = 1 if last else min(12, 1 + int(lt * 2))
    for i in range(n):
        x = 180 + (i % 4) * 190; y = 420 + (i // 4) * 380
        if last: x, y = 300, 600
        w, h = (170, 240) if not last else (480, 680)
        d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
        for k in range(6 if not last else 10): d.rectangle([x + 14, y + 30 + k * (h // 12), x + w - 14, y + 38 + k * (h // 12)], fill=(160, 150, 140))
        if not last:
            d.line([(x + 10, y + 10), (x + w - 10, y + h - 10)], fill=(200, 20, 20), width=8); d.line([(x + w - 10, y + 10), (x + 10, y + h - 10)], fill=(200, 20, 20), width=8)
        else:
            d.text((x + w / 2, y + 60), 'YILDIZ AİLESİ', font=F('bold', 48), fill=(40, 30, 26), anchor='mm'); d.text((x + w / 2, y + h - 60), '13', font=F('title', 80), fill=(200, 20, 20), anchor='mm')
SC = [
    dict(u=1, bg='door_in', cast=[('NE', 640, 1650)], cam=(560, 1150, 1.0, 1.1)),
    dict(u=6, bg='door_in', cast=[('NE', 700, 1650, [1, 3, 5]), ('E', 300, 1700, [2, 4])], cam=(520, 1150, 1.05, 1.15)),
    dict(u=7, bg='void', fx=contracts, cam=(540, 960, 1.0, 1.1)),
    dict(u=10, bg='living', k=(0.7, 0.68, 0.7), cast=[('NE', 720, 1600, [7, 9]), ('E', 300, 1600, [8])], cam=(540, 1150, 1.05, 1.2)),
    dict(u=None, bg='void', fx=lambda f, t, lt: contracts(f, t, lt, True), cam=(540, 950, 1.0, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(6) + 3.0
STING2 = E(LAST) - 2.0
TENSE0 = S(4)
FLICK = lambda t: t > S(9)
SFX = [('knock', 1.0), ('knock', 1.5), ('knock', 2.0), ('knock', 2.5), ('creak', S(10) + 1.0)]
