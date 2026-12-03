EPNO, TITLE = 16, '1987'
exec(open('/home/claude/apt13/sc.py').read())
def screen(f, t, lt, mode=0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(10, 10, 12)); d.rectangle([120, 300, 960, 1300], fill=(30, 30, 32)); d.rectangle([160, 340, 920, 1260], fill=(210, 205, 180) if mode != 3 else (245, 245, 240))
    if mode == 0:
        off = int(lt * 220) % 300
        for k in range(14): d.rectangle([200, 360 + ((k * 70 - off) % 880), 880, 360 + ((k * 70 - off) % 880) + 30], fill=(150, 145, 125))
    elif mode in (1, 2):
        d.text((540, 420), 'YANGIN', font=F('title', 90), fill=(30, 26, 22), anchor='mm'); d.text((540, 510), '13 Kasım 1987 · Sükûn Apartmanı', font=F('bold', 34), fill=(50, 40, 34), anchor='mm')
        for k in range(6): d.rectangle([200, 570 + k * 44, 880, 590 + k * 44], fill=(150, 145, 125))
        d.rectangle([220, 860, 860, 1220], fill=(120, 116, 100))
        for i in range(9): put(f, spr('man' if i % 3 else 'woman', 200, rim=(140, 140, 130), light=(0, -1), col=(40, 38, 34)), 270 + i * 70, 1220)
        if mode == 2: glow(f, 330, 1100, (255, 230, 150), 120, int(90 + 60 * math.sin(t * 5)))
    else:
        sign(f, 'Okuyacağınızı biliyordum.', 540, 800, 50, (120, 20, 20), int(255 * ease(lt / 2)))
    glow(f, 540, 800, (230, 220, 190), 500, 40)
SC = [
    dict(u=1, bg='ext', k=(0.6, 0.6, 0.7), cam=(540, 1000, 1.0, 1.1)),
    dict(u=2, bg='void', cast=[('D', 320, 1750), ('EM', 760, 1750, [1])], fx=lambda f, t, lt: screen(f, t, lt, 0), cam=(540, 1100, 1.0, 1.05)),
    dict(u=3, bg='void', fx=lambda f, t, lt: screen(f, t, lt, 0), cam=(540, 800, 1.1, 1.3)),
    dict(u=8, bg='void', fx=lambda f, t, lt: screen(f, t, lt, 1), cast=[('D', 260, 1800, [3, 5, 7]), ('EM', 820, 1800, [4, 6])], cam=(540, 800, 1.1, 1.3)),
    dict(u=11, bg='void', fx=lambda f, t, lt: screen(f, t, lt, 2), cam=(380, 1050, 1.5, 2.2)),
    dict(u=None, bg='void', fx=lambda f, t, lt: screen(f, t, lt, 0 if lt < 3 else 3), cam=(540, 800, 1.1, 1.4)),
]
def stage(t): return run(SC, t)
STING1 = S(3) + 0.3
STING2 = S(11) + 3.3
TENSE0 = S(3)
FLICK = lambda t: t > S(11)
SFX = [('tap', S(2) + 1.0), ('tap', S(2) + 2.0), ('motor', S(11), S(11) + 3.0)]
