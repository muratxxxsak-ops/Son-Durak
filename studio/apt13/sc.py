# Shared scene helpers for Apartman 13 episodes 7+.  stage.py does: exec(open('/home/claude/apt13/sc.py').read())
COLDR = (150, 170, 230)
HUS = dict(rim=(255, 150, 80), light=(0.8, -0.5), col=(16, 12, 10))
NER = dict(rim=WARM, light=(-0.6, -0.8), col=(22, 20, 24), hair='ponytail', coat='long', coat_col=(70, 70, 78, 255))
EMI = dict(rim=WARM, light=(0.6, -0.8), col=(14, 18, 22), hair='beanie')
SAA = dict(rim=WARM, light=(-0.6, -0.8), col=(24, 18, 16), hair='braid', coat='long', coat_col=(70, 50, 40, 255))
KERX = dict(rim=(190, 200, 230), light=(-0.6, -0.8), col=(10, 10, 14))
KIR = dict(rim=(255, 60, 40), light=(0.0, -1.0), col=(4, 4, 6))
CHAR = {'K': ('man', 800, KEREM), 'E': ('woman', 790, ELIF), 'D': ('woman', 700, DENIZ), 'A': ('child', 410, ALI),
        'H': ('man', 760, HUS), 'NE': ('woman', 780, NER), 'EM': ('man', 770, EMI), 'S': ('woman', 720, SAA),
        'KX': ('man', 800, KERX), 'KI': ('man', 880, KIR)}
_dk = {}
def dark(n, k=(0.35, 0.38, 0.5)):
    key = (n, k)
    if key not in _dk:
        f = bg(n).copy(); a = np.asarray(f, np.float32); a[..., :3] *= np.array(k); _dk[key] = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return _dk[key]
def paper(f, lines, k, x=330, y=1010, size=44):
    if k <= 0: return
    d = ImageDraw.Draw(f); fnt = F('serif', size)
    d.rounded_rectangle([x - 50, y - 60, x + 470, y + 70 * len(lines) + 20], 10, fill=(226, 214, 180))
    for i, s in enumerate(lines):
        n = int(len(s) * min(1, max(0, k * len(lines) - i))); d.text((x, y + i * 70), s[:n], font=fnt, fill=(30, 20, 18))
def sign(f, txt, x, y, size=120, col=(230, 220, 200), a=255):
    lay = Image.new('RGBA', (W, H)); ImageDraw.Draw(lay).text((x, y), txt, font=F('title', size), fill=col + (int(a),), anchor='mm'); f.alpha_composite(lay)
def glow(f, x, y, col=(255, 200, 120), r=220, a=110):
    g = Image.new('RGBA', (r * 2, r * 2)); ImageDraw.Draw(g).ellipse([r // 2, r // 2, r * 3 // 2, r * 3 // 2], fill=col + (a,)); f.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 4)), (int(x - r), int(y - r)))
def shadowless(f, x, y): pass
def run(SC, t):
    """SC: list of scenes. keys: u=end line index (exclusive start of next; None=last), bg, k=dark tuple or None,
    cast=[(code, x, y, talk_lines, extra_kw)], cam=(fx, fy, z0, z1), fx=callable(f, t, lt), walk={code: (x0, x1, dur)}"""
    s0 = 0.0
    for sc in SC:
        end = S(sc['u']) - 0.3 if sc.get('u') is not None else 1e9
        if t < end or sc is SC[-1]:
            lt = t - s0; dur = (min(end, E(LAST) + 2.0) - s0) or 1.0
            f = (dark(sc['bg'], sc['k']) if sc.get('k') else bg(sc['bg'])).copy()
            cold = sc.get('k') is not None
            if sc.get('pre'): sc['pre'](f, t, lt)
            for c in sc.get('cast', []):
                code, x, y = c[0], c[1], c[2]; tl = c[3] if len(c) > 3 else []; ex = c[4] if len(c) > 4 else {}
                kind, h, st = CHAR[code]; st = dict(st)
                if cold and code not in ('H', 'KI'): st['rim'] = COLDR
                st.update(ex)
                wk = sc.get('walk', {}).get(code)
                if wk and lt < wk[2]:
                    walker(f, kind, h, wk[0] + (wk[1] - wk[0]) * ease(lt / wk[2]), y, lt * 5, **st); continue
                if wk: x = wk[1]
                if tl and talk(tl) and 'rarm' not in ex: st['rarm'] = 'forward'
                put(f, spr(kind, h, **st), x, y)
            if sc.get('fx'): sc['fx'](f, t, lt)
            fx, fy, z0, z1 = sc.get('cam', (540, 1150, 1.0, 1.08))
            return f, fx, fy, z0 + (z1 - z0) * ease(lt / dur)
        s0 = end
def corridor(f, t, lt, door=None, open_=0.0, fire=0.0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(18, 14, 12))
    d.polygon([(0, 0), (400, 700), (400, 1350), (0, H)], fill=(44, 36, 30)); d.polygon([(W, 0), (680, 700), (680, 1350), (W, H)], fill=(38, 30, 26))
    d.polygon([(0, H), (W, H), (680, 1350), (400, 1350)], fill=(30, 26, 24)); d.rectangle([400, 700, 680, 1350], fill=(10, 8, 8))
    for i, (x0, x1, y0, y1, side) in enumerate([(60, 220, 330, 1650, 'L'), (250, 350, 560, 1470, 'L'), (860, 1020, 330, 1650, 'R'), (730, 830, 560, 1470, 'R')]):
        num = ['1301', '1302', '1304', '1303'][i]
        d.polygon([(x0, y0 + (40 if side == 'L' else 0)), (x1, y0 + (0 if side == 'L' else 40)), (x1, y1 - (0 if side == 'L' else 40)), (x0, y1 - (40 if side == 'L' else 0))], fill=(70, 50, 36))
        d.text(((x0 + x1) / 2, y0 + 80), num, font=F('bold', 30 if i % 2 else 40), fill=(200, 170, 120), anchor='mm')
        if door == num and open_ > 0:
            d.polygon([(x0 + 10, y0 + 60), (x0 + 10 + (x1 - x0 - 20) * (1 - open_), y0 + 60), (x0 + 10 + (x1 - x0 - 20) * (1 - open_), y1 - 60), (x0 + 10, y1 - 60)], fill=(6, 4, 4))
            glow(f, (x0 + x1) / 2, (y0 + y1) / 2, (255, 190, 110), 200, int(90 * open_)); d = ImageDraw.Draw(f)
    glow(f, 540, 1020, (255, 120, 60) if fire else (200, 180, 150), 360, int(40 + 100 * fire))
    particles(f, t, ASH, (190, 185, 180), up=fire > 0, n=60, speed=25 + 60 * fire)
def apt87(f, t, lt, photo=0.0):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(60, 46, 34)); d.rectangle([0, 1350, W, H], fill=(44, 32, 24))
    d.rectangle([140, 400, 420, 800], fill=(40, 40, 60)); d.rectangle([600, 480, 900, 760], fill=(90, 70, 50)); d.rectangle([250, 1150, 830, 1220], fill=(100, 70, 40)); d.rectangle([280, 1220, 310, 1400], fill=(70, 50, 30)); d.rectangle([770, 1220, 800, 1400], fill=(70, 50, 30))
    sign(f, '13.11.1987', 750, 560, 40, (220, 200, 160))
    if photo > 0:
        d.rectangle([470, 980, 610, 1150], fill=(230, 220, 190)); d.rectangle([485, 995, 595, 1120], fill=(120, 110, 96))
        put(f, spr('man', 120, **dict(KEREM, rim=(240, 220, 180))), 540, 1120); glow(f, 540, 1060, (255, 220, 160), 140, int(110 * photo))
    particles(f, t, ASH, (170, 160, 150), n=25, speed=10)
def noshadow(f, x, y, show=True):
    if show: ImageDraw.Draw(f).ellipse([x - 140, y - 20, x + 140, y + 20], fill=(10, 8, 8))
