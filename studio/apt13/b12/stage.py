EPNO, TITLE = 12, 'Kira Günü'
exec(open('/home/claude/apt13/sc.py').read())
def cal(f, t, lt):
    d = ImageDraw.Draw(f); d.rounded_rectangle([340, 620, 740, 1100], 20, fill=(230, 224, 210)); d.rectangle([340, 620, 740, 740], fill=(160, 30, 30))
    d.text((540, 680), 'KİRA GÜNÜ', font=F('bold', 46), fill=(255, 255, 255), anchor='mm'); d.text((540, 930), '13', font=F('title', 200), fill=(30, 20, 20), anchor='mm')
def tap(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(14, 16, 20)); d.rectangle([380, 600, 700, 660], fill=(150, 150, 160)); d.rectangle([520, 660, 560, 760], fill=(150, 150, 160))
    for k in range(40):
        y = 760 + ((k * 37 + t * 900) % 900); d.ellipse([530 + 6 * math.sin(k), y, 552 + 6 * math.sin(k), y + 40], fill=(40, 38, 40))
    d.ellipse([300, 1560, 780, 1720], fill=(30, 28, 30)); particles(f, t, ASH, (120, 120, 120), up=True, n=25, speed=30)
def mirror(f, t, lt, stay=False):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(18, 20, 26)); d.rectangle([260, 300, 820, 1300], fill=(70, 80, 96), outline=(140, 130, 110), width=14)
    mir = Image.new('RGBA', (W, H)); x = 540 if not stay else 540
    put(mir, spr('man', 900, **dict(KEREM, rim=(170, 180, 200))), x, 1500)
    if stay and lt > 3:
        dd = ImageDraw.Draw(mir); dd.arc([500, 540, 580, 600], 20, 160, fill=(240, 240, 240), width=6)
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rectangle([274, 314, 806, 1286], fill=255)
    mir.putalpha(Image.fromarray(np.minimum(np.asarray(mir.getchannel('A')), np.asarray(mk)))); f.alpha_composite(mir)
    if stay: put(f, spr('man', 1000, **dict(KEREM, rim=(120, 130, 160))), 1000 - 300 * ease(lt / 2), 1900)
    else: put(f, spr('man', 1000, **dict(KEREM, rim=(120, 130, 160))), 760, 1900)
SC = [
    dict(u=1, bg='living', fx=cal, cam=(540, 860, 1.0, 1.2)),
    dict(u=4, bg='living', cast=[('K', 720, 1600, [1, 3]), ('E', 330, 1600, [2])], cam=(540, 1150, 1.05, 1.12)),
    dict(u=8, bg='door_in', cast=[('H', 640, 1640, [5, 7]), ('E', 260, 1700, [6])], cam=(500, 1200, 1.05, 1.15)),
    dict(u=9, bg='void', fx=tap, cam=(540, 1000, 1.0, 1.2)),
    dict(u=10, bg='void', fx=lambda f, t, lt: mirror(f, t, lt), cam=(540, 900, 1.0, 1.1)),
    dict(u=11, bg='void', fx=lambda f, t, lt: mirror(f, t, lt, True), cam=(540, 700, 1.0, 1.8)),
    dict(u=None, bg='bedroom', k=(0.35, 0.38, 0.5), cast=[('K', 620, 1650, [11]), ('E', 330, 1650)], cam=(540, 1150, 1.1, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(8) + 0.3
STING2 = S(10) + 3.2
TENSE0 = S(8)
FLICK = lambda t: S(8) < t < E(LAST)
SFX = [('knock', S(4) + 3.0), ('knock', S(4) + 3.5), ('knock', S(4) + 4.0), ('knock', S(4) + 4.5), ('fire', S(8), E(8))]
