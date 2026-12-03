EPNO, TITLE = 40, 'On Dördüncü Aile'
exec(open('/home/claude/apt13/sc.py').read())
def window(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([380, 150, 520, 260], fill=(255, 210, 140)); glow(f, 450, 205, (255, 200, 120), 120, 100)
    put(f, spr('woman', 110, **dict(NER, rim=(255, 200, 140))), 450, 262)
def ad(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(40, 40, 44)); d.rectangle([260, 500, 820, 1300], fill=(250, 240, 120))
    for i, s in enumerate(['KİRALIK DAİRE', '12. kat · eşyalı', 'Çok uygun fiyat!']): d.text((540, 650 + i * 150), s, font=F('title' if i == 0 else 'bold', 64 if i == 0 else 52), fill=(30, 30, 30), anchor='mm')
def rules(f, t, lt):
    paper(f, ['1. 03:00 asansör yok.', '2. Üç vuruş: açma.', '...', '7. Yöneticiye cevap verme.'], ease(lt / 5), 300, 820, 40)
def ind(f, t, lt):
    n = str(min(12, 10 + int(lt / 1.5))) if lt < 4.5 else '13'
    indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (4.2 < lt < 4.8))
    if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
GIRL = dict(DENIZ, coat='dress', coat_col=(120, 60, 80, 255))
SC = [
    dict(u=1, bg='ext', cam=(540, 1100, 1.0, 1.1)),
    dict(u=3, bg='boiler', cast=[('D', 300, 1620, [1]), ('H', 620, 1620, [2])], cam=(460, 1150, 1.05, 1.12)),
    dict(u=4, bg='ext', fx=window, cast=[('K', 760, 1750)], cam=(450, 600, 1.0, 2.2)),
    dict(u=6, bg='ext', cast=[('K', 760, 1750, [4])], cam=(540, 1100, 1.0, 1.1)),
    dict(u=8, bg='void', fx=ad, cam=(540, 900, 1.0, 1.2)),
    dict(u=9, bg='hall', cast=[('E', 300, 1650, [], dict(coat_col=(40, 70, 60, 255))), ('A', 520, 1650, [8], dict(GIRL, h=None) if False else dict(hair='ponytail')), ('K', 760, 1650, [], dict(col=(30, 30, 40)))], cam=(540, 1150, 1.05, 1.15)),
    dict(u=11, bg='door_in', k=(0.35, 0.38, 0.5), fx=rules, cam=(540, 1050, 1.0, 1.3)),
    dict(u=None, bg='hall_night', fx=ind, cam=(540, 500, 1.2, 1.8)),
]
def stage(t): return run(SC, t)
STING1 = S(3) + 3.0
STING2 = E(LAST) - 0.4
TENSE0 = S(9)
FLICK = lambda t: t > S(11)
SFX = [('motor', S(11), E(LAST)), ('creak', S(9) + 0.5)]
