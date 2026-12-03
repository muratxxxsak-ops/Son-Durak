EPNO, TITLE = 6, "Ali'nin Arkadaşı"
AL_D = dict(ALI, rim=(255, 230, 200), light=(0.6, -0.8)); EL_D = dict(ELIF, rim=(255, 230, 200)); DZ_D = dict(DENIZ, rim=(255, 230, 200))
def dark(n, k=(0.35, 0.38, 0.5)):
    f = bg(n).copy(); a = np.asarray(f, np.float32); a[..., :3] *= np.array(k); return Image.fromarray(a.astype(np.uint8), 'RGBA')
KN = None
def note(f, k):
    if k <= 0: return
    d = ImageDraw.Draw(f); txt = ['Cuma gecesi. Saat üç.', 'Asansörde bekliyorum.']
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf', 44)
    for i, s in enumerate(txt):
        n = int(len(s) * min(1, max(0, k * 2 - i))); d.text((330, 1010 + i * 60), s[:n], font=fnt, fill=(14, 14, 18))
def stage(t):
    global KN
    if KN is None: KN = dark('kids_room')
    if t < S(1) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D, rarm='raise' if int(t * 2) % 2 else 'forward'), 600, 1600 - 10 * abs(math.sin(t * 4)))
        return f, 560, 1150, 1.05 + 0.1 * ease(t / S(1))
    if t < S(5) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D, rarm='forward' if talk([2, 4]) else 'down'), 600, 1600)
        put(f, spr('woman', 790, **EL_D), 860, 1600); put(f, spr('woman', 700, **DZ_D, rarm='forward' if talk([3]) else 'down'), 200, 1600)
        return f, 540, 1150, 1.06
    if t < S(6) - 0.3:
        f = bg('kids_room').copy(); return f, 470, 700, 1.0 + 1.0 * ease((t - S(5) + 0.3) / 6)
    if t < S(8) - 0.3:
        f = bg('kids_room').copy(); put(f, spr('child', 420, **AL_D), 600, 1600); put(f, spr('woman', 790, **EL_D, rarm='forward' if talk([6]) else 'down'), 860, 1600)
        return f, 600, 1150, 1.08
    if t < S(10) - 0.3:
        f = KN.copy(); put(f, spr('woman', 790, **dict(EL_D, rim=(150, 170, 230))), 960, 1640); return f, 500, 900, 1.0 + 0.4 * ease((t - S(8)) / 10)
    if t < S(10) - 0.3:
        f = KN.copy(); put(f, spr('child', 300, **dict(AL_D, rim=(150, 170, 230))), 330, 1150); return f, 420, 900, 1.25
    f = bg('kids_room').copy(); note(f, ease((t - S(10) - 2.0) / (E(LAST) - S(10) - 2.0)))
    return f, 470, 1030, 1.0 + 0.9 * ease((t - S(10) + 0.3) / 6)
STING1 = S(5) + 5.0
STING2 = E(LAST) - 0.6
TENSE0 = S(5)
FLICK = lambda t: S(8) < t < S(11)
SFX = [('tap', S(8) + 6.0), ('tap', S(8) + 6.3), ('tap', S(8) + 6.6), ('tap', S(8) + 7.3)]
