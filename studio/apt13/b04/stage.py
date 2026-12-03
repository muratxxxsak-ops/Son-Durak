EPNO, TITLE = 4, 'Üç Vuruş'
DZ_N = dict(DENIZ, rim=(150, 170, 230)); EL_N = dict(ELIF, rim=(150, 170, 230)); AL_N = dict(ALI, rim=(150, 170, 230))
def dark(n, k=(0.35, 0.38, 0.5)):
    f = bg(n).copy(); a = np.asarray(f, np.float32); a[..., :3] *= np.array(k); return Image.fromarray(a.astype(np.uint8), 'RGBA')
DOORN = None
def feet(f, a=1.0):
    if a <= 0: return
    d = ImageDraw.Draw(f)
    for x in (480, 600): d.rectangle([x - 36, 1490, x + 36, 1500], fill=(10, 8, 8))
def stage(t):
    global DOORN
    if DOORN is None: DOORN = dark('door_in')
    if t < S(1) - 0.3:
        f = dark('bedroom', (0.8, 0.8, 0.9)); return f, 540, 1150, 1.0 + 0.2 * ease(t / S(1))
    if t < S(3) - 0.3:
        f = dark('living'); put(f, spr('woman', 790, **EL_N), 380, 1560); put(f, spr('woman', 700, **DZ_N, rarm='forward' if talk([2]) else 'down'), 720, 1560)
        return f, 540, 1150, 1.08
    if t < S(4) - 0.3:
        f = DOORN.copy(); feet(f); return f, 540, 1450, 1.0 + 0.9 * ease((t - S(3)) / (E(3) - S(3)))
    if t < S(6) - 0.3:
        f = dark('living'); put(f, spr('woman', 790, **EL_N, rarm='forward' if talk([5]) else 'down'), 380, 1560); put(f, spr('child', 400, **AL_N), 760, 1600)
        return f, 560, 1180, 1.08
    if t < S(9) - 0.3:
        f = DOORN.copy(); feet(f); lt = t - S(6) + 0.3; k = ease(lt / 5)
        if lt < 5: walker(f, 'child', 420, 900 - 260 * k, 1640, lt * 4, **AL_N)
        else: put(f, spr('child', 420, **AL_N, rarm='raise'), 640, 1640)
        z = 1.08 if t < S(7) else 1.08 + 0.4 * ease((t - S(7)) / 4)
        return f, 600, 1250, z
    if t < S(10) - 0.3:
        f = DOORN.copy(); feet(f); put(f, spr('child', 420, **AL_N, rarm='raise'), 640, 1640); return f, 600, 1300, 1.3
    if t < S(11) - 0.4:
        f = DOORN.copy(); lt = t - S(10) + 0.3; feet(f, 1.0 if lt < 6 else 0)
        d = ImageDraw.Draw(f); kd = (int(max(0, lt - 3.0) / 0.9) % 2 == 1) and lt < 6.0
        d.ellipse([680, 980, 720, 1020], fill=(40, 34, 30)); d.rectangle([640, 992 + (22 if kd else 0), 720, 1008 + (22 if kd else 0)], fill=(210, 180, 110))
        put(f, spr('woman', 700, **DZ_N, larm='forward', rarm='forward'), 400, 1660)
        return f, 560, 1100, 1.25
    f = dark('hall_night', (1, 1, 1)); lt = t - S(11) + 0.4; n = '13' if lt > 2.5 else '12'
    indicator(f, n, (255, 40, 30) if n == '13' else (255, 140, 70), not (n == '13' and int(t * 9) % 4 == 0))
    if n == '13': f.alpha_composite(RED_GLOW, (240, 240))
    return f, 540, 600, 1.4
STING1 = S(3) + 1.0
STING2 = S(7) + 0.2
TENSE0 = S(3)
FLICK = lambda t: S(3) < t < E(LAST)
SFX = [('knock', S(0) + 8.6), ('knock', S(0) + 9.4), ('knock', S(0) + 10.2), ('breath', S(4) - 1.5), ('creak', S(10) + 3.5), ('creak', S(10) + 4.4), ('creak', S(10) + 5.3), ('motor', S(11), E(11) + 0.4)]
