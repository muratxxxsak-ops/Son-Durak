EPNO, TITLE = 24, 'Elif Fark Eder'
exec(open('/home/claude/apt13/sc.py').read())
def listw(f, t, lt, extra=False):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(30, 26, 24)); d.rectangle([260, 420, 820, 1500], fill=(240, 236, 220))
    items = ['Ekmek', 'Süt', 'Çay'] + (['Leblebi şekeri', 'Akide'] if extra else [])
    for i, s in enumerate(items):
        n = int(len(s) * min(1, max(0, lt * 0.8 - i))) if not extra else len(s)
        d.text((330, 560 + i * 130), s[:n], font=F('serif', 64), fill=(30, 30, 60) if i < 3 else (120, 20, 20))
    if not extra:
        x = 330 + 30 * min(lt, 4); put(f, spr('child', 260, rim=(200, 190, 180), col=(30, 26, 24)), -100, -100)
SC = [
    dict(u=1, bg='living', k=(0.6, 0.6, 0.7), cast=[('KX', 760, 1600)], cam=(760, 1150, 1.05, 1.2)),
    dict(u=2, bg='kitchen_night', cast=[('E', 540, 1600)], cam=(540, 1100, 1.0, 1.1)),
    dict(u=4, bg='kitchen_night', cast=[('E', 300, 1600, [2]), ('KX', 760, 1600, [3])], cam=(540, 1150, 1.05, 1.1)),
    dict(u=5, bg='void', fx=lambda f, t, lt: listw(f, t, lt), cast=[('KX', 900, 1900, [], dict(larm='forward'))], cam=(540, 900, 1.0, 1.2)),
    dict(u=7, bg='kitchen_night', cast=[('E', 300, 1600, [5]), ('KX', 760, 1600, [6], dict(larm='forward'))], cam=(540, 1150, 1.08, 1.15)),
    dict(u=8, bg='void', fx=lambda f, t, lt: listw(f, t, lt, True), cam=(540, 1000, 1.0, 1.4)),
    dict(u=10, bg='kitchen_night', cast=[('E', 300, 1600, [8, 10]), ('KX', 760, 1600, [9])], cam=(540, 1150, 1.1, 1.15)),
    dict(u=None, bg='kitchen_night', k=(0.45, 0.45, 0.6), cast=[('KX', 760, 1600)], cam=(760, 900, 1.2, 2.0)),
]
def stage(t): return run(SC, t)
STING1 = S(4) + 3.0
STING2 = S(10) + 0.4
TENSE0 = S(4)
FLICK = lambda t: False
SFX = [('tap', S(4) + 1.0), ('tap', S(4) + 1.6), ('tap', S(4) + 2.2)]
