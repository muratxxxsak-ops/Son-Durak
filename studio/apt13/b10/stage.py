EPNO, TITLE = 10, 'Ses'
exec(open('/home/claude/apt13/sc.py').read())
def ph(f, t, lt, txt): phone(f, txt)
def call(f, t, lt):
    d = ImageDraw.Draw(f); d.rounded_rectangle([340, 520, 740, 1300], 50, fill=(12, 14, 20)); d.rounded_rectangle([360, 560, 720, 1260], 30, fill=(24, 30, 44))
    d.text((540, 760), 'Kerem', font=F('bold', 60), fill=(230, 230, 240), anchor='mm')
    d.text((540, 860), '00:13' if lt > 1.0 else '00:12', font=F('bold', 50), fill=(255, 80, 60) if lt > 1.0 else (180, 190, 210), anchor='mm')
    if lt > 1.0: d.text((540, 1000), 'Arama sona erdi', font=F('bold', 40), fill=(200, 200, 210), anchor='mm')
SC = [
    dict(u=1, bg='ext', k=(0.4, 0.42, 0.55), cam=(540, 1000, 1.0, 1.15)),
    dict(u=2, bg='living', cast=[('K', 700, 1600, [1]), ('E', 360, 1600)], cam=(540, 1150, 1.05, 1.1)),
    dict(u=3, bg='kitchen_night', cast=[('E', 540, 1600)], cam=(540, 1100, 1.0, 1.15)),
    dict(u=6, bg='door_in', k=(0.35, 0.38, 0.5), cast=[('E', 300, 1700, [4])], cam=(560, 1200, 1.05, 1.2)),
    dict(u=7, bg='kitchen_night', cast=[('E', 540, 1600)], fx=lambda f, t, lt: phone(f, 'Kerem'), cam=(600, 1200, 1.1, 1.35)),
    dict(u=10, bg='kitchen_night', cast=[('E', 540, 1600, [8])], fx=lambda f, t, lt: phone(f, 'Kerem'), cam=(560, 1150, 1.2, 1.25)),
    dict(u=12, bg='door_in', k=(0.3, 0.32, 0.45), fx=lambda f, t, lt: glow(f, 540, 1000, (255, 90, 60), 300, int(40 + 30 * math.sin(t * 4))), cam=(540, 1000, 1.0, 1.4)),
    dict(u=None, bg='void', fx=call, cam=(540, 900, 1.0, 1.25)),
]
def stage(t): return run(SC, t)
STING1 = S(3) + 0.2
STING2 = S(11) + 0.3
TENSE0 = S(3)
FLICK = lambda t: S(3) < t < E(LAST)
SFX = [('ding', S(3) - 0.8), ('breath', S(11) - 1.6)]
