EPNO, TITLE = 15, 'Kayıp Kat'
exec(open('/home/claude/apt13/sc.py').read())
def plan(f, t, lt, reveal=0.0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(20, 22, 30)); d.rectangle([160, 260, 920, 1620], fill=(222, 212, 180))
    for k in range(13):
        y = 1500 - k * 90; d.rectangle([260, y, 820, y + 80], outline=(60, 70, 120), width=3); d.text((230, y + 40), str(k) if k else 'Z', font=F('bold', 30), fill=(60, 70, 120), anchor='mm')
    y = 1500 - 13 * 90
    d.rectangle([260, y, 820, y + 80], fill=(240, 238, 230))
    if reveal > 0:
        lay = Image.new('RGBA', (W, H)); ld = ImageDraw.Draw(lay); a = int(255 * reveal)
        ld.rectangle([260, y, 820, y + 80], outline=(140, 30, 30, a), width=4)
        for i in range(4): ld.text((330 + i * 140, y + 40), f'130{i + 1}', font=F('bold', 30), fill=(140, 30, 30, a), anchor='mm')
        f.alpha_composite(lay); glow(f, 540, y + 40, (255, 240, 200), 340, int(70 * reveal))
    d = ImageDraw.Draw(f)
    if lt > 0 and reveal >= 1: d.text((620, 1590), '1987 · Kat iptal edilmiştir.', font=F('serif', 30), fill=(100, 30, 30), anchor='mm')
SC = [
    dict(u=1, bg='bedroom', cast=[('D', 320, 1650), ('EM', 740, 1650)], fx=lambda f, t, lt: ImageDraw.Draw(f).rectangle([300, 1600, 800, 1660], fill=(222, 212, 180)), cam=(540, 1200, 1.0, 1.1)),
    dict(u=3, bg='void', fx=lambda f, t, lt: plan(f, t, lt), cam=(540, 900, 1.0, 1.15)),
    dict(u=4, bg='void', fx=lambda f, t, lt: plan(f, t, lt), cam=(540, 400, 1.6, 1.8)),
    dict(u=6, bg='void', fx=lambda f, t, lt: plan(f, t, lt, ease(lt / 5)), cam=(540, 400, 1.6, 1.9)),
    dict(u=7, bg='void', fx=lambda f, t, lt: plan(f, t, lt, 1.0), cam=(540, 1100, 1.0, 1.0)),
    dict(u=8, bg='door_in', cast=[('EM', 300, 1700)], walk={'NE': (1100, 700, 4)}, cam=(540, 1150, 1.05, 1.1)),
    dict(u=12, bg='door_in', cast=[('EM', 300, 1700, [9]), ('NE', 700, 1650, [8, 10]), ('D', 120, 1720)], cam=(520, 1150, 1.05, 1.15)),
    dict(u=None, bg='door_in', k=(0.55, 0.55, 0.6), cast=[('NE', 640, 1650, [12]), ('D', 300, 1720)], cam=(600, 1000, 1.1, 1.6)),
]
def stage(t): return run(SC, t)
STING1 = S(4) + 3.5
STING2 = E(LAST) - 1.5
TENSE0 = S(7)
FLICK = lambda t: t > S(12)
SFX = [('knock', S(7) + 1.4), ('knock', S(7) + 1.9), ('knock', S(7) + 2.4), ('knock', S(7) + 2.9)]
