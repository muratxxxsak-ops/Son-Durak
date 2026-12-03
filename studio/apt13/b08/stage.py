EPNO, TITLE = 8, 'Merdiven'
exec(open('/home/claude/apt13/sc.py').read())
def num(f, n):
    c = f.getpixel((20, 650)); ImageDraw.Draw(f).rectangle([30, 560, 340, 780], fill=c); sign(f, str(n), 185, 665, 150, (200, 190, 170), 220)
def floors(f, t, lt): num(f, min(12, 1 + int(lt * 0.9)))
def floors2(f, t, lt): num(f, min(12, 10 + int(lt / 1.6)))
def ashsteps(f, t, lt):
    d = ImageDraw.Draw(f)
    for i in range(7): d.rectangle([200 + i * 40, 1500 - i * 110, 900, 1500 - i * 110 + 26], fill=(70, 68, 66))
    particles(f, t, ASH, (190, 190, 190), up=True, n=30, speed=12)
def walled(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([300, 500, 780, 1500], fill=(60, 54, 50))
    for r in range(14):
        for c in range(5): d.rectangle([300 + c * 96 + (r % 2) * 48, 500 + r * 72, 300 + c * 96 + (r % 2) * 48 + 90, 500 + r * 72 + 66], outline=(40, 36, 34), width=4)
    sign(f, '1 3', 540, 420, 110, (120, 110, 100), 160); glow(f, 540, 900, (240, 240, 255), 320, 60)
def voice(f, t, lt):
    walled(f, t, lt); glow(f, 540, 900, (255, 120, 80), 360, int(60 + 40 * math.sin(t * 3)))
SC = [
    dict(u=1, bg='hall', k=(0.6, 0.6, 0.65), cast=[('D', 540, 1650)], cam=(540, 1100, 1.0, 1.1), fx=floors),
    dict(u=3, bg='hall', k=(0.55, 0.55, 0.6), walk={'D': (100, 540, 6)}, cast=[('D', 540, 1650, [1, 3])], cam=(540, 1100, 1.0, 1.1), fx=floors2),
    dict(u=4, bg='void', fx=ashsteps, cast=[('D', 320, 1700)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=6, bg='void', fx=ashsteps, cast=[('D', 320, 1700, [5])], cam=(540, 1000, 1.1, 1.3)),
    dict(u=8, bg='void', fx=walled, cast=[('D', 200, 1750, [7], dict(rarm='forward'))], cam=(540, 800, 1.0, 1.35)),
    dict(u=10, bg='void', fx=walled, cast=[('D', 200, 1750, [9])], cam=(400, 1200, 1.15, 1.25)),
    dict(u=12, bg='void', fx=voice, cast=[('D', 200, 1750)], cam=(540, 900, 1.0, 1.3)),
    dict(u=None, bg='kitchen_night', cast=[('E', 540, 1600)], cam=(540, 1100, 1.0, 1.5)),
]
def stage(t): return run(SC, t)
STING1 = S(4) + 0.5
STING2 = S(11) - 0.3
TENSE0 = S(4)
FLICK = lambda t: S(10) < t < E(11)
SFX = [('creak', S(4) + 2.0), ('breath', S(7) - 1.6), ('tap', S(10) + 2.0), ('tap', S(10) + 2.4)]
