"""Animal body puzzle "Where does a butterfly taste?" (25 Dec 2026, new eye/attention format).
One drawn animal per level, three marked body parts (A / B / C), one is the surprising true answer.
Every animal is drawn here with PIL (no outside artwork). Facts live in ANIMALS and must be checked before a new one is added.
levels_mode only. spec: hook_big, hook_say, seed, rounds[{label, task, say, animal, card, time}], bonus_text.
The hook question of level 1 is the headline of the first frame; other levels use ANIMALS[..]['q']."""
import math
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_back, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, shake, level_pop, strip_on

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
BW, BH = GX1 - GX0, GY1 - GY0
INK = (40, 28, 40)
K = 2      # supersampling

class Pen:
    """draws in board coordinates (960 x 1125) on a K times larger canvas"""
    def __init__(s, card): s.im = Image.new('RGB', (BW * K, BH * K), card); s.d = ImageDraw.Draw(s.im)
    def el(s, x, y, rx, ry, fill, w=10): s.d.ellipse([v * K for v in (x - rx, y - ry, x + rx, y + ry)], fill=fill, outline=INK if w else None, width=w * K)
    def line(s, pts, fill=INK, w=14):
        s.d.line([(x * K, y * K) for x, y in pts], fill=fill, width=w * K, joint='curve')
        for x, y in (pts[0], pts[-1]): s.el(x, y, w / 2, w / 2, fill, 0)
    def limb(s, pts, fill, w=26): s.line(pts, INK, w + 16); s.line(pts, fill, w)
    def poly(s, pts, fill, w=10):
        s.d.polygon([(x * K, y * K) for x, y in pts], fill=fill); s.line(list(pts) + [pts[0]], INK, w)
    def arc(s, x, y, r, a0, a1, w=10): s.d.arc([v * K for v in (x - r, y - r, x + r, y + r)], a0, a1, fill=INK, width=w * K)
    def eye(s, x, y, r): s.el(x, y, r, r, (255, 255, 255), 8); s.el(x + r * .2, y, r * .5, r * .5, INK, 0)
    def done(s): return s.im.resize((BW, BH), Image.LANCZOS)

def blob(cx, cy, rx, ry, rot, n=40):
    c, s = math.cos(rot), math.sin(rot); out = []
    for k in range(n):
        a = 2 * math.pi * k / n; x, y = rx * math.cos(a), ry * math.sin(a); out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out

def butterfly(p):
    for k in range(8):          # flower
        a = k * math.pi / 4; p.el(480 + 165 * math.cos(a), 985 + 62 * math.sin(a), 92, 50, (255, 130, 170), 8)
    p.el(480, 980, 120, 52, (255, 210, 60), 10)
    p.poly(blob(640, 330, 290, 165, -1.0), (255, 150, 40)); p.poly(blob(690, 590, 215, 135, .25), (255, 190, 70))
    for x, y, r in ((730, 170, 34), (655, 300, 52), (560, 430, 34), (790, 610, 44), (680, 580, 34)): p.el(x, y, r, r, (255, 240, 200), 8)
    for x0, x1 in ((420, 400), (470, 480), (520, 560)): p.line([(x0, 700), (x0 + (x1 - x0) * 2, 820), (x1, 940)], INK, 13)
    p.poly(blob(505, 660, 190, 48, .32), (92, 66, 84)); p.el(310, 575, 74, 70, (92, 66, 84))
    p.line([(290, 515), (240, 420), (180, 350)], INK, 10); p.line([(330, 510), (320, 400), (290, 310)], INK, 10)
    p.el(178, 346, 16, 16, INK, 0); p.el(289, 306, 16, 16, INK, 0); p.eye(288, 565, 34)

def cricket(p):
    g = (120, 180, 70); dk = (84, 140, 50)
    p.d.rectangle((0, 905 * K, BW * K, BH * K), fill=(196, 160, 110)); p.line([(0, 905), (BW, 905)], INK, 8)
    p.line([(190, 470), (150, 330), (250, 180), (420, 120)], INK, 9); p.line([(230, 460), (240, 340), (350, 240), (520, 210)], INK, 9)
    p.limb([(470, 700), (500, 800), (470, 895)], dk, 22)
    p.poly(blob(570, 620, 290, 105, .06), g)
    for x in (560, 640, 720): p.arc(x - 90, 640, 90, -55, 55, 8)
    p.poly([(330, 500), (820, 560), (870, 610), (560, 640), (340, 620)], (150, 205, 95))
    p.poly(blob(350, 580, 95, 110, 0), dk); p.el(225, 560, 105, 112, g); p.eye(190, 520, 36); p.arc(185, 590, 42, 20, 130, 9)
    p.limb([(330, 680), (250, 760), (290, 895)], g, 26)
    p.limb([(610, 660), (760, 390), (850, 890)], g, 34); p.poly(blob(690, 520, 160, 46, -1.07), g)

def crab(p):
    r = (235, 84, 60); dk = (200, 56, 44)
    p.d.rectangle((0, 930 * K, BW * K, BH * K), fill=(250, 220, 150)); p.line([(0, 930), (BW, 930)], INK, 8)
    for s in (-1, 1):
        for k, (dx, y) in enumerate(((400, 700), (400, 830), (330, 950))): p.limb([(480 + s * 230, 690 + k * 35), (480 + s * (dx - 40), 640 + k * 90), (480 + s * dx, y + 40)], dk, 26)
        p.limb([(480 + s * 250, 590), (480 + s * 360, 500), (480 + s * 330, 390)], dk, 38)
        cx = 480 + s * 325; p.el(cx, 300, 108, 118, r); p.poly([(cx, 300), (cx - 46, 165), (cx + 46, 165)], CARD[0], 10)
        p.d.polygon([(v[0] * K, v[1] * K) for v in ((cx - 62, 158), (cx + 62, 158), (cx + 44, 178), (cx - 44, 178))], fill=CARD[0])
        p.limb([(480 + s * 90, 520), (480 + s * 100, 420)], dk, 18); p.eye(480 + s * 100, 395, 46)
    p.el(480, 670, 300, 205, r, 12)
    for x, y, q in ((300, 610, 22), (345, 560, 14), (660, 610, 22), (615, 560, 14)): p.el(x, y, q, q, (255, 150, 120), 0)
    p.arc(480, 560, 70, 25, 155, 11)

def star(p):
    o = (255, 140, 60); cx, cy = 480, 590
    def ring(R, r2, col, w):
        pts = []
        for k in range(200):
            a = 2 * math.pi * k / 200 - math.pi / 2; q = (1 + math.cos(5 * (a + math.pi / 2))) / 2; q = q ** 1.5
            pts.append((cx + (r2 + (R - r2) * q) * math.cos(a), cy + (r2 + (R - r2) * q) * math.sin(a)))
        p.poly(pts, col, w)
    p.d.rectangle((0, 0, BW * K, BH * K), fill=CARD[0])
    ring(445, 165, o, 12)
    for k in range(5):
        a = 2 * math.pi * k / 5 - math.pi / 2
        for j in range(1, 7): p.el(cx + j * 54 * math.cos(a), cy + j * 54 * math.sin(a), 17 - j, 17 - j, (255, 205, 140), 0)
        for s in (-1, 1):
            for j in range(1, 5): p.el(cx + j * 58 * math.cos(a) - s * (44 - j * 7) * math.sin(a), cy + j * 58 * math.sin(a) + s * (44 - j * 7) * math.cos(a), 9, 9, (222, 100, 34), 0)

CARD = [(255, 255, 255)]
# parts: letter -> (name, target x,y (what the marker points at), label x,y)
ANIMALS = {
    # contact chemoreceptors on the tarsi (feet)
    'butterfly': dict(fn=butterfly, q='WHERE DOES IT TASTE?', a='B', win='WITH ITS FEET!', fact='It tastes a leaf by standing on it',
                      parts=dict(A=('EYES', 288, 565, 150, 700), B=('FEET', 480, 925, 200, 860), C=('WINGS', 730, 330, 800, 60))),
    # tympanal organs on the front tibiae, just below the knee
    'cricket': dict(fn=cricket, q='WHERE ARE ITS EARS?', a='C', win='ON ITS FRONT LEGS!', fact='Its ears sit just below the knees',
                    parts=dict(A=('HEAD', 240, 480, 130, 90), B=('BACK LEGS', 822, 760, 780, 290), C=('FRONT LEGS', 262, 790, 260, 1030))),
    # gastric mill: three hard teeth inside the stomach
    'crab': dict(fn=crab, q='WHERE ARE ITS TEETH?', a='B', win='IN ITS STOMACH!', fact='It grinds food inside its stomach',
                 parts=dict(A=('MOUTH', 480, 628, 480, 90), B=('STOMACH', 480, 775, 480, 1030), C=('LEGS', 90, 690, 130, 520))),
    # one simple eye (ocellus) at the tip of every arm
    'star': dict(fn=star, q='WHERE ARE ITS EYES?', a='A', win='ON ITS ARM TIPS!', fact='One tiny eye at the end of every arm',
                 parts=dict(A=('ARM TIPS', 886, 455, 800, 250), B=('CENTER', 480, 590, 480, 1040), C=('ARMPITS', 370, 445, 150, 170))),
}

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 3.2)), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=ANIMALS[rd['animal']]['win'].capitalize(), delay=0.1, min=2.6 if i == n - 1 else 2.0, pad=0.1))
    return segs

def setup(ctx):
    ctx.boards = []
    for rd in ctx.spec['rounds']:
        CARD[0] = tuple(rd.get('card', (255, 255, 255))); p = Pen(CARD[0]); ANIMALS[rd['animal']]['fn'](p); ctx.boards.append(p.done())
    print('where answers', [ANIMALS[r['animal']]['a'] for r in ctx.spec['rounds']])

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.7))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out.append((s['start'], 'ding', 0.9))
    return out

COL = dict(A=(230, 40, 70), B=(30, 110, 240), C=(140, 50, 200))
def tag(d, L, name, tx, ty, lx, ly, col, sc=1.0, r=36):
    f = font('archivo', int(46 * sc)); txt = f'{L} · {name}'; w = d.textlength(txt, font=f) / 2 + 28; h = 40 * sc
    lx = min(max(lx, w + 14), BW - w - 14)
    d.line((lx, ly, tx, ty), fill=(255, 255, 255), width=18); d.line((lx, ly, tx, ty), fill=col, width=9)
    d.ellipse((tx - r - 5, ty - r - 5, tx + r + 5, ty + r + 5), outline=(255, 255, 255), width=20); d.ellipse((tx - r, ty - r, tx + r, ty + r), outline=col, width=10)
    d.rounded_rectangle((lx - w, ly - h, lx + w, ly + h), radius=h, fill=col, outline=(255, 255, 255), width=6)
    d.text((lx, ly), txt, font=f, fill=(255, 255, 255), anchor='mm')

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; an = ANIMALS[rd['animal']]
    im = bg(ctx, t, spec.get('bg_style', 'blobs')); d = ImageDraw.Draw(im); T = s['end'] - s['start']; card = tuple(rd.get('card', (255, 255, 255)))
    b = ctx.boards[ri].copy(); rev = s['kind'] == 'reveal'
    if rev: b = Image.blend(b, Image.new('RGB', b.size, card), 0.35 * clamp01(lt / 0.2))
    bd = ImageDraw.Draw(b)
    for L, (name, tx, ty, lx, ly) in an['parts'].items():
        if rev and L == an['a']: continue
        tag(bd, L, name, tx, ty, lx, ly, mix(COL[L], (175, 175, 185), 0.85 * clamp01(lt / 0.2)) if rev else COL[L], r=36 if rev else 36 + 5 * math.sin(t * 7 + ord(L) * 2))
    if rev:
        name, tx, ty, lx, ly = an['parts'][an['a']]
        for k in range(2):
            q = (lt * 1.1 + k * .5) % 1.0; r = 36 + 90 * q; bd.ellipse((tx - r, ty - r, tx + r, ty + r), outline=mix((20, 170, 80), card, q), width=8)
        tag(bd, an['a'], name, tx, ty, lx, ly, (20, 160, 75), 1.0 + 0.3 * ease_back(lt / 0.3), r=44)
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=card, outline=(20, 160, 75) if rev else pal['acc'], width=9); im.paste(b, (GX0, GY0))
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, sc = (an['win'], 1 + .18 * math.exp(-lt * 7)) if rev else (spec['hook_big'] if ri == 0 else an['q'], level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, sc, maxw=900); d = ImageDraw.Draw(im)
    if not rev:
        rem = T - lt; hot = rem < 1.2; ox, oy = shake(t, 5 if hot else 0); cx, cy = W / 2 + ox, 1652 + oy
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, (255, 60, 60) if hot else pal['acc'], mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
    else:
        d.text((W / 2, 1640), an['fact'], font=font('archivo', 46), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    return im
