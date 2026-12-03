EPNO, TITLE = 39, 'Asansör İner'
exec(open('/home/claude/apt13/sc.py').read())
GHOST = dict(ALI, rim=(220, 230, 255), col=(150, 150, 170))
MEH = dict(KIR, rim=(255, 220, 180), col=(60, 50, 44))
def butter(f, t, lt):
    corridor(f, t, lt); particles(f, t, DUST, (255, 240, 200), up=True, n=50, speed=30); glow(f, 540, 1000, (255, 240, 210), 500, 70)
def walkaway(f, t, lt):
    butter(f, t, lt); k = ease(lt / 8); put(f, spr('man', 820, **MEH), 600 - 300 * k, 1720 - 300 * k, scale=1 - 0.5 * k, alpha=1 - k); put(f, spr('child', 420, **GHOST), 700 - 330 * k, 1700 - 300 * k, scale=1 - 0.5 * k, alpha=0.8 * (1 - k))
def white(f, t, lt): d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(220, 220, 214)); d.rectangle([400, 700, 680, 1350], fill=(240, 240, 236))
def ind(f, t, lt):
    n = str(min(12, 10 + int(lt / 1.5))) if lt < 4.5 else '13'
    indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (4.2 < lt < 4.8))
    if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
SC = [
    dict(u=1, bg='void', pre=butter, cast=[('KI', 600, 1720, [], dict(MEH))], cam=(540, 1100, 1.0, 1.1)),
    dict(u=4, bg='void', pre=butter, cast=[('KI', 700, 1720, [1, 3], dict(MEH)), ('H', 300, 1750, [2])], cam=(500, 1150, 1.05, 1.15)),
    dict(u=5, bg='void', fx=walkaway, cam=(540, 1150, 1.0, 1.2)),
    dict(u=8, bg='void', pre=white, cast=[('EM', 700, 1750, [6]), ('D', 380, 1750, [7])], cam=(540, 1150, 1.0, 1.1)),
    dict(u=9, bg='living', cast=[('E', 260, 1600), ('K', 440, 1600), ('D', 620, 1600), ('A', 760, 1620), ('EM', 900, 1600)], cam=(560, 1150, 1.0, 1.1)),
    dict(u=10, bg='hall_night', pre=lambda f, t, lt: indicator(f, '9', (255, 140, 70)), cast=[('D', 820, 1750)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=None, bg='hall_night', fx=ind, cam=(540, 500, 1.2, 1.8)),
]
def stage(t): return run(SC, t)
STING1 = S(9) + 0.3
STING2 = S(10) + 4.6
TENSE0 = S(9)
FLICK = lambda t: t > S(10)
SFX = [('motor', S(9), S(11)), ('breath', S(11) - 1.6)]
