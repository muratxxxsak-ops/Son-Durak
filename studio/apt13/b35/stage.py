EPNO, TITLE = 35, "Nermin'in Sonu"
exec(open('/home/claude/apt13/sc.py').read())
def scr13(f, t, lt): corridor(f, t, lt, fire=1.0); sign(f, '13', 900, 900, 120, (255, 80, 50), 200)
def pull(f, t, lt):
    corridor(f, t, lt, '1304', 1 - ease(lt / 6), fire=1.0); k = ease(lt / 4)
    put(f, spr('woman', 640, **dict(NER, rim=(255, 120, 60))), 540 + 380 * k, 1650 - 300 * k, scale=1 - 0.5 * k, alpha=1 - k)
def folder(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(20, 16, 14))
    for i in range(12):
        x = 180 + (i % 4) * 190; y = 420 + (i // 4) * 380; d.rectangle([x, y, x + 170, y + 240], fill=(232, 226, 210))
        a = int(255 * (1 - ease(lt / 3 - i * 0.15)))
        if a > 0:
            lay = Image.new('RGBA', (W, H)); ld = ImageDraw.Draw(lay); ld.line([(x + 10, y + 10), (x + 160, y + 230)], fill=(200, 20, 20, a), width=8); ld.line([(x + 160, y + 10), (x + 10, y + 230)], fill=(200, 20, 20, a), width=8); f.alpha_composite(lay)
SC = [
    dict(u=1, bg='void', pre=lambda f, t, lt: corridor(f, t, lt, fire=1.0), walk={'NE': (-100, 640, 6)}, cast=[('NE', 640, 1700, [], dict(rim=(255, 140, 80)))], cam=(540, 1100, 1.0, 1.1)),
    dict(u=5, bg='void', pre=lambda f, t, lt: corridor(f, t, lt, fire=1.0), cast=[('NE', 700, 1700, [1, 3], dict(rim=(255, 140, 80))), ('EM', 300, 1750, [2], dict(rim=(255, 140, 80))), ('D', 120, 1800, [4], dict(rim=(255, 140, 80)))], cam=(500, 1150, 1.0, 1.1)),
    dict(u=7, bg='void', pre=scr13, cast=[('NE', 600, 1700, [6], dict(rim=(255, 140, 80)))], cam=(760, 1000, 1.1, 1.5)),
    dict(u=10, bg='void', pre=lambda f, t, lt: corridor(f, t, lt, fire=1.0), cast=[('NE', 600, 1700, [9], dict(rim=(255, 90, 40))), ('H', 200, 1800, [8])], cam=(540, 1100, 1.05, 1.15)),
    dict(u=11, bg='void', fx=pull, cam=(700, 1100, 1.0, 1.2)),
    dict(u=None, bg='void', fx=folder, cam=(540, 960, 1.0, 1.2)),
]
def stage(t): return run(SC, t)
STING1 = S(6) + 1.2
STING2 = S(10) + 2.0
TENSE0 = S(5)
FLICK = lambda t: S(6) < t < S(11)
SFX = [('fire', 0, E(LAST)), ('creak', S(10) + 4.0)]
