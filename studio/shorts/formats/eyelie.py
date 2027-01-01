"""Your eyes lie (1 Jan 2027, new eye/attention format): classic geometric illusions as a 5 level quiz with a built-in proof.
Every level asks one question (A, B or SAME?). The reveal does not just tell the answer, it SHOWS it: the distracting parts
fade away and the two shapes slide next to each other between guide lines. The last level is a trap: there the two really differ.
All lengths are constants below and are the same numbers that are drawn, see SIZES (printed at setup). levels_mode only.
spec: hook_big, hook_say, rounds[{label, task, say, time, kind: arrows|circles|grays|wall|rails, find, options, answer, found_say, fact}], bonus_text."""
import math
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_in_out, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, level_headline, level_pop, strip_on

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
BW, BH = GX1 - GX0, GY1 - GY0
Z = 2                                   # supersampling
INK = (34, 30, 52); RED = (230, 30, 50); ORANGE = (255, 132, 24); BLUE = (38, 96, 226)
LINE, ORB, GRAY, RAIL_A, RAIL_B = 500, 84, (128, 128, 128), 336, 368
BIG, SMALL = 6, 8                       # gray circles around the two orange ones
SIZES = dict(arrows=(LINE, LINE), circles=(2 * ORB, 2 * ORB), grays=(GRAY[0], GRAY[0]), rails=(RAIL_A, RAIL_B))

class Pen:
    """ImageDraw with board coordinates"""
    def __init__(s, im): s.d = ImageDraw.Draw(im)
    def line(s, pts, fill, w): s.d.line([(x * Z, y * Z) for x, y in pts], fill=fill, width=int(w * Z), joint='curve')
    def cap(s, x0, y0, x1, y1, fill, w):
        s.line([(x0, y0), (x1, y1)], fill, w)
        for x, y in ((x0, y0), (x1, y1)): s.orb(x, y, w / 2, fill)
    def orb(s, x, y, r, fill): s.d.ellipse([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=fill)
    def box(s, x0, y0, x1, y1, fill, r=0): s.d.rounded_rectangle([x0 * Z, y0 * Z, x1 * Z - 1, y1 * Z - 1], r * Z, fill=fill)
    def text(s, x, y, t, size, fill): s.d.text((x * Z, y * Z), t, font=font('anton', size * Z), fill=fill, anchor='mm')
    def dash(s, x0, y0, x1, y1, fill, w=6):
        n = int(math.hypot(x1 - x0, y1 - y0) // 26)
        for k in range(0, n, 2): a, b = k / n, (k + 1) / n; s.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill, w)

def lerp(a, b, t): return a + (b - a) * t

def arrows(p, cd, a, im):
    """Mueller-Lyer: two lines of LINE px, fins in or out"""
    x0, x1 = BW / 2 - LINE / 2, BW / 2 + LINE / 2
    for k, y in enumerate((lerp(330, 470, a), lerp(720, 580, a))):
        col = (BLUE, ORANGE)[k]; f = mix(INK, cd, clamp01(p * 2.5)); u = (1, -1)[k] * 92
        for x, s in ((x0, 1), (x1, -1)):
            for v in (-1, 1): p_ = (x + s * u, y + v * 92); pen(im).cap(x, y, *p_, f, 17)
        pen(im).line([(x0, y), (x1, y)], col, 19); pen(im).text(70, y, 'AB'[k], 92, col)
    if a > .6:
        for x in (x0, x1): pen(im).dash(x, 360, x, 690, RED)

def circles(p, cd, a, im):
    """Ebbinghaus: two orange discs of radius ORB"""
    q = pen(im); g = mix((126, 134, 158), cd, clamp01(p * 2.5)); pos = [(372, 372), (716, 838)]
    for (cx, cy), n, D, r in zip(pos, (BIG, SMALL), (240, 130), (106, 27)):
        for k in range(n): t = 2 * math.pi * k / n; q.orb(cx + D * math.cos(t), cy + D * math.sin(t), r, g)
    for k, ((cx, cy), tx) in enumerate(zip(pos, (BW / 2 - 130, BW / 2 + 130))):
        x, y = lerp(cx, tx, a), lerp(cy, 540, a); q.orb(x, y, ORB, ORANGE); q.text(x, y, 'AB'[k], 76, (255, 255, 255))
    if a > .6:
        for y in (540 - ORB, 540 + ORB): q.dash(170, y, BW - 170, y, RED)

def grays(p, cd, a, im):
    """simultaneous contrast: two squares of exactly GRAY on a dark to light background"""
    g = Image.linear_gradient('L').rotate(90).resize((BW * Z, BH * Z)).point(lambda v: int(14 + v * .9)); im.paste(Image.merge('RGB', (g, g, g))); q = pen(im); s = 105
    if g.getpixel((5, 5)) > g.getpixel((BW * Z - 5, 5)): im.paste(im.transpose(Image.FLIP_LEFT_RIGHT))
    xa, xb, y = 190, BW - 190, 540
    for k, x in enumerate((xa, xb)):
        q.box(x - s, y - s, x + s, y + s, GRAY); q.text(x, y - s - 80, 'AB'[k], 92, ((255, 255, 255), INK)[k])
    if a > 0: m = BW / 2; d_ = (m - xa) * a; q.box(xa, y - s, xa + d_ + 1, y + s, GRAY); q.box(xb - d_ - 1, y - s, xb, y + s, GRAY)
    if a > .98:
        for v in (-1, 1): q.dash(xa - s, y + v * (s + 12), xb + s, y + v * (s + 12), RED)

def wall(p, cd, a, im):
    """cafe wall: every gray line is exactly horizontal"""
    q = pen(im); rows = 10; h = 92; y0 = 40; w = 96; f = clamp01(p * 1.6) * .86
    for r in range(rows):
        off = (0, .25, .5, .25)[r % 4] * w * 1.0 - 2 * w
        for c in range(7): x = off + c * 2 * w; q.box(x, y0 + r * h, x + w, y0 + (r + 1) * h, mix((16, 16, 22), cd, f))
    for r in range(rows + 1): q.line([(0, y0 + r * h), (BW * (a if p > 0 else 1), y0 + r * h)], RED if p > 0 else (134, 134, 140), 6 if p == 0 else 9)
    if p > 0 and a < 1:
        for r in range(rows + 1): q.line([(BW * a, y0 + r * h), (BW, y0 + r * h)], (134, 134, 140), 6)

def rails(p, cd, a, im):
    """Ponzo on railway tracks. TRAP: B is really longer (RAIL_B > RAIL_A), but the far bar looks at least as long"""
    q = pen(im); m = BW / 2; f = clamp01(p * 2.5) * .9; top, bot = 110, 1010
    half = lambda y: lerp(78, 440, (y - top) / (bot - top))
    for k in range(11): y = top + (bot - top) * (k / 10) ** 1.75; q.line([(m - half(y) * 1.16, y), (m + half(y) * 1.16, y)], mix((150, 104, 66), cd, f), lerp(9, 36, (y - top) / (bot - top)))
    for s in (-1, 1): q.d.polygon([((m + s * v) * Z, y * Z) for v, y in ((74, top), (84, top), (462, bot), (424, bot))], fill=mix((84, 90, 110), cd, f))
    for k, (ln, y) in enumerate(((RAIL_A, lerp(300, 480, a)), (RAIL_B, lerp(800, 580, a)))):
        q.box(m - ln / 2, y - 24, m + ln / 2, y + 24, (BLUE, ORANGE)[k])
        if k and a > .6:
            for s in (-1, 1): q.box(min(m + s * RAIL_A / 2, m + s * ln / 2), y - 24, max(m + s * RAIL_A / 2, m + s * ln / 2), y + 24, RED)
        q.text(m, y, 'AB'[k], 44, (255, 255, 255))
    if a > .6:
        for s in (-1, 1): q.dash(m + s * RAIL_A / 2, 380, m + s * RAIL_A / 2, 690, RED)

KINDS = dict(arrows=arrows, circles=circles, grays=grays, wall=wall, rails=rails)
def pen(im): return Pen(im)

_c = {}
def board(rd, p):
    """p = 0 question, 0..1 proof"""
    key = (rd['kind'], round(p, 3))
    if p in (0, 1) and key in _c: return _c[key]
    cd = tuple(rd.get('card', (250, 250, 252))); im = Image.new('RGB', (BW * Z, BH * Z), cd)
    KINDS[rd['kind']](p, cd, ease_in_out(clamp01((p - .25) / .75)), im)
    pen(im).text(BW / 2, BH - 56, rd['options'] if p == 0 else rd.get('proof', ''), 62, rd.get('opt_ink') and tuple(rd['opt_ink']) or INK)
    im = im.resize((BW, BH), Image.LANCZOS)
    if p in (0, 1): _c[key] = im
    return im

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd.get('found_say'), delay=0.1, min=2.8 if i == n - 1 else 2.0, pad=0.15))
    return segs

def setup(ctx): print('eyelie sizes (A, B):', SIZES, '| gray circles:', BIG, '+', SMALL, '=', BIG + SMALL)

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.6))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out += [(s['start'], 'ding', 0.9), (s['start'] + .25, 'whoosh', 0.5)]
    return out

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; rev = s['kind'] == 'reveal'
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im)
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=tuple(rd.get('card', (250, 250, 252))), outline=pal['acc'], width=7)
    im.paste(board(rd, max(.001, clamp01(lt / 1.0)) if rev else 0), (GX0, GY0)); d = ImageDraw.Draw(im)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (rd['answer'], 1 + .18 * math.exp(-lt * 7)) if rev else (level_headline(spec, ri, rd['find']), level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=860); d = ImageDraw.Draw(im)
    if rev:
        d.rounded_rectangle((60, 1578, W - 60, 1706), radius=36, fill=(255, 255, 255), outline=pal['acc'], width=6)
        d.text((W / 2, 1610), spec.get('fact_label', 'WHY?'), font=font('archivo', 30), fill=(200, 30, 60), anchor='mm')
        size = 62
        while d.textlength(rd['fact'], font=font('anton', size)) > W - 180: size -= 2
        d.text((W / 2, 1662), rd['fact'], font=font('anton', size), fill=(20, 20, 40), anchor='mm')
    else:
        T = s['end'] - s['start']; rem = T - lt; cx, cy = W / 2, 1652
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
        if not strip_on(ctx, t) and not (t < 5.1 and spec.get('prev_bonus')): d.text((W / 2, 1785), 'Trust your eyes?', font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    return im
