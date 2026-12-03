EPNO, TITLE = 5, 'Kapıcı'
HUS = dict(rim=(255, 150, 80), light=(0.8, -0.5), col=(16, 12, 10))
EL_B = dict(ELIF, rim=(255, 150, 80), light=(-0.8, -0.5))
def stage(t):
    if t < S(2) - 0.3:
        f = bg('boiler').copy(); lt = t; k = ease(lt / 8); walker(f, 'woman', 790, -60 + 300 * k, 1600, lt * 5, **EL_B) if lt < 8 else put(f, spr('woman', 790, **EL_B), 240, 1600)
        return f, 540, 1100, 1.0 + 0.1 * ease(lt / 12)
    if t < S(9) - 0.3:
        f = bg('boiler').copy()
        put(f, spr('woman', 790, **EL_B, rarm='forward' if talk([3, 5, 7]) else 'down'), 240, 1600)
        put(f, spr('man', 760, **HUS, larm='forward' if talk([4, 6, 8]) and int(t) % 2 else 'down'), 600, 1620)
        z = 1.05 + 0.15 * ease((t - S(2)) / (S(9) - S(2)))
        return f, 420, 1150, z
    if t < S(10) - 0.3:
        f = bg('boiler').copy(); lt = t - S(9) + 0.3; return f, 300, 820, 1.0 + 1.3 * ease(lt / 5)
    f = bg('boiler').copy()
    put(f, spr('woman', 790, **EL_B), 240, 1600); put(f, spr('man', 760, **HUS, head_dx=1), 600, 1620)
    if t > S(12) - 0.3: return f, 600, 1000, 1.0 + 0.8 * ease((t - S(12) + 0.3) / 6)
    return f, 420, 1150, 1.15
STING1 = S(4) + 3.0
STING2 = S(9) + 4.5
TENSE0 = S(4)
FLICK = lambda t: False
SFX = [('fire', 0, E(LAST)), ('creak', 1.0)]
