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
