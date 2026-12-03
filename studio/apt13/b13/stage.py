EPNO, TITLE = 13, 'Işık'
exec(open('/home/claude/apt13/sc.py').read())
def door9(f, t, lt, light=True):
    d = ImageDraw.Draw(f); d.rectangle([340, 520, 740, 1500], fill=(58, 40, 30)); d.rectangle([360, 540, 720, 1480], outline=(40, 26, 20), width=8)
    d.rectangle([300, 900, 780, 960], fill=(200, 190, 160)); d.text((540, 930), 'MÜHÜRLÜ', font=F('bold', 40), fill=(140, 30, 30), anchor='mm')
    sign(f, '9', 540, 440, 100, (200, 190, 170), 220); d.ellipse([650, 1000, 680, 1030], fill=(20, 14, 10))
    if light:
        a = int(140 + 60 * math.sin(t * 13) * math.sin(t * 5)); d.rectangle([340, 1490, 740, 1510], fill=(255, 210, 120)); glow(f, 540, 1520, (255, 200, 110), 300, a // 2)
def keyhole(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(0, 0, 0))
    ins = Image.new('RGBA', (W, H)); idd = ImageDraw.Draw(ins); idd.rectangle([0, 0, W, H], fill=(90, 64, 36)); idd.rectangle([0, 1200, W, H], fill=(60, 40, 24))
    idd.rectangle([200, 1080, 880, 1150], fill=(120, 80, 40)); glow(ins, 540, 700, (255, 210, 130), 380, 120)
    turn = lt > 4
    for i, (k, x, h) in enumerate([('man', 290, 640), ('woman', 470, 600), ('child', 640, 380), ('child', 790, 340)]):
        put(ins, spr(k, h, rim=(255, 200, 120), light=(0, -1), col=(10, 8, 6), head_dx=0 if not turn else (1 if x < 540 else -1)), x, 1240)
        if turn:
            for ex in (-9, 9): idd.ellipse([x + ex - 5, 1240 - h * 0.93, x + ex + 5, 1240 - h * 0.93 + 10], fill=(255, 250, 230))
    mk = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mk); md.ellipse([240, 300, 840, 900], fill=255); md.polygon([(380, 800), (700, 800), (820, 1500), (260, 1500)], fill=255)
    ins.putalpha(mk.filter(ImageFilter.GaussianBlur(8))); f.alpha_composite(ins)
def mirror_lag(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([700, 500, 980, 1300], fill=(56, 64, 78), outline=(130, 120, 100), width=10)
    mir = Image.new('RGBA', (W, H)); put(mir, spr('woman', 600, **dict(DENIZ, rim=(150, 170, 230)), larm='forward', rarm='forward'), 840, 1380)
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rectangle([710, 510, 970, 1290], fill=255)
    mir.putalpha(Image.fromarray(np.minimum(np.asarray(mir.getchannel('A')), np.asarray(mk)))); f.alpha_composite(mir)
SC = [
    dict(u=1, bg='hall', k=(0.55, 0.55, 0.62), walk={'D': (100, 300, 5)}, cast=[('D', 300, 1700)], cam=(540, 1100, 1.0, 1.1)),
    dict(u=3, bg='void', fx=door9, cast=[('D', 180, 1750, [2])], cam=(540, 1100, 1.0, 1.2)),
    dict(u=5, bg='void', fx=door9, cast=[('D', 180, 1750, [4])], cam=(540, 1300, 1.15, 1.35)),
    dict(u=6, bg='void', fx=door9, cast=[('D', 520, 1750, [], dict(larm='forward'))], cam=(640, 1010, 1.3, 2.4)),
    dict(u=8, bg='void', fx=keyhole, cam=(540, 800, 1.0, 1.25)),
    dict(u=9, bg='void', fx=lambda f, t, lt: door9(f, t, lt, False), cast=[('D', 180, 1750)], cam=(540, 1100, 1.2, 1.0)),
    dict(u=11, bg='door_in', cast=[('E', 260, 1650, [9]), ('D', 520, 1650, [10])], cam=(540, 1150, 1.05, 1.1)),
    dict(u=None, bg='door_in', k=(0.6, 0.6, 0.7), cast=[('E', 260, 1650), ('D', 480, 1650)], fx=mirror_lag, cam=(800, 900, 1.1, 1.7)),
]
def stage(t): return run(SC, t)
STING1 = S(7) + 0.3
STING2 = S(11) + 2.0
TENSE0 = S(3)
FLICK = lambda t: S(6) < t < E(7) or t > S(11)
SFX = [('tap', S(3) + 1.0), ('tap', S(3) + 1.6), ('breath', S(5) - 1.6), ('creak', S(8) + 0.5)]
