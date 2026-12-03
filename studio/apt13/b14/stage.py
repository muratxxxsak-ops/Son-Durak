EPNO, TITLE = 14, 'Sesli Okuma'
exec(open('/home/claude/apt13/sc.py').read())
def box(f, t, lt, read=False, open_=False):
    d = ImageDraw.Draw(f); d.rectangle([380, 1360, 700, 1600], fill=(110, 80, 50), outline=(60, 40, 24), width=6)
    if open_: d.polygon([(380, 1360), (700, 1360), (740, 1260), (420, 1260)], fill=(90, 64, 40))
    d.text((540, 1480), '13', font=F('title', 110), fill=(20, 16, 14), anchor='mm')
    if read: glow(f, 540, 1480, (255, 60, 30), 200, int(80 + 50 * math.sin(t * 8)))
def truck(f, x, y, s=1.0):
    d = ImageDraw.Draw(f); d.rectangle([x - 90 * s, y - 50 * s, x + 90 * s, y], fill=(170, 30, 26)); d.rectangle([x + 20 * s, y - 90 * s, x + 90 * s, y - 50 * s], fill=(150, 26, 22))
    d.line([(x - 90 * s, y - 70 * s), (x + 10 * s, y - 110 * s)], fill=(200, 200, 200), width=int(8 * s))
    for wx in (-55, 55): d.ellipse([x + wx * s - 22 * s, y - 22 * s, x + wx * s + 22 * s, y + 22 * s], fill=(20, 20, 20))
    d.ellipse([x - 60 * s, y - 60 * s, x + 10 * s, y - 10 * s], fill=(30, 26, 24, 180))
def blackout(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(4, 4, 8)); d.polygon([(520, 700), (560, 700), (900, 1700), (180, 1700)], fill=(30, 30, 40))
    box(f, t, lt, True, True); truck(f, 540, 1340, 0.9)
SC = [
    dict(u=1, bg='boiler', k=(0.7, 0.65, 0.6), cam=(540, 1100, 1.0, 1.1)),
    dict(u=3, bg='boiler', k=(0.7, 0.65, 0.6), cast=[('K', 760, 1620, [1]), ('A', 300, 1620, [2])], fx=box, cam=(540, 1250, 1.05, 1.15)),
    dict(u=5, bg='boiler', k=(0.7, 0.65, 0.6), cast=[('A', 300, 1620, [4], dict(rarm='raise'))], fx=lambda f, t, lt: box(f, t, lt, lt > 6), cam=(460, 1400, 1.2, 1.6)),
    dict(u=7, bg='void', fx=lambda f, t, lt: (ImageDraw.Draw(f).rectangle([0, 0, W, H], fill=(3, 3, 6)), indicator(f, '13', (255, 40, 30), int(t * 4) % 3 != 0)), cast=[('K', 640, 1700, [6], dict(rim=(80, 80, 120))), ('A', 400, 1700, [], dict(rim=(80, 80, 120)))], cam=(540, 1000, 1.0, 1.1)),
    dict(u=9, bg='void', fx=blackout, cam=(540, 1350, 1.2, 1.6)),
    dict(u=10, bg='boiler', k=(0.7, 0.65, 0.6), cast=[('A', 540, 1620)], fx=lambda f, t, lt: truck(f, 600, 1380, 0.5), cam=(560, 1300, 1.3, 1.8)),
    dict(u=None, bg='boiler', cast=[('K', 760, 1620, [11]), ('A', 560, 1620), ('H', 260, 1620, [10, 12])], cam=(480, 1150, 1.05, 1.25)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 0.2
STING2 = S(9) + 0.5
TENSE0 = S(4)
FLICK = lambda t: S(5) < t < S(9)
SFX = [('motor', S(5) + 0.5, E(6)), ('creak', S(7) + 1.0), ('breath', S(10) - 1.6)]
