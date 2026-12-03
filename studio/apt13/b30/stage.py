EPNO, TITLE = 30, 'Yer Değiştirme'
exec(open('/home/claude/apt13/sc.py').read())
def mirrorK(f, t, lt, lines=0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(16, 12, 12)); d.rectangle([260, 300, 820, 1350], fill=(50, 46, 46), outline=(120, 100, 80), width=14)
    mir = Image.new('RGBA', (W, H)); put(mir, spr('man', 900, **dict(KEREM, rim=(255, 150, 90), col=(26, 20, 18)), larm='forward', rarm='forward'), 540, 1500)
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rectangle([274, 314, 806, 1336], fill=255)
    mir.putalpha(Image.fromarray((np.minimum(np.asarray(mir.getchannel('A')), np.asarray(mk)) * (1 - lines)).astype(np.uint8))); f.alpha_composite(mir)
    if lines > 0:
        d = ImageDraw.Draw(f)
        for i in range(4): d.line([(400 + i * 90, 600), (380 + i * 90, 1000)], fill=(220, 220, 220), width=10)
    particles(f, t, ASH, (170, 160, 150), n=40, speed=20)
def wall4(f, t, lt):
    d = ImageDraw.Draw(f)
    for i in range(4): d.line([(420 + i * 70, 700), (400 + i * 70, 1050)], fill=(20, 16, 14), width=14)
SC = [
    dict(u=1, bg='bedroom', k=(0.35, 0.3, 0.3), fx=lambda f, t, lt: particles(f, t, ASH, (170, 160, 150), n=40, speed=20), cast=[('D', 300, 1650)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=2, bg='void', fx=lambda f, t, lt: mirrorK(f, t, lt), cam=(540, 900, 1.0, 1.15)),
    dict(u=9, bg='void', pre=lambda f, t, lt: mirrorK(f, t, lt), cast=[('D', 160, 1900, [3, 5, 7], dict(rim=(255, 150, 90)))], cam=(540, 1000, 1.05, 1.15)),
    dict(u=10, bg='void', fx=lambda f, t, lt: mirrorK(f, t, lt, ease(lt / 4)), cam=(540, 800, 1.1, 1.5)),
    dict(u=None, bg='bedroom', k=(0.35, 0.38, 0.5), pre=wall4, cast=[('D', 760, 1650)], cam=(540, 1000, 1.0, 1.4)),
]
def stage(t): return run(SC, t)
STING1 = S(1) + 0.5
STING2 = E(LAST) - 0.6
TENSE0 = S(1)
FLICK = lambda t: S(1) < t < S(10)
SFX = [('breath', S(10) - 1.6), ('knock', E(LAST) - 0.6)]
