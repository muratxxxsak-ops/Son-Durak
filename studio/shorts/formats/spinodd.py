"""One spins the wrong way (29 Dec 2026, new eye/attention format).
A grid of identical spinning things; one turns against the others. Start angles are random, so a paused frame
carries no information at all: only motion gives it away (oddone board + ghost idea). levels_mode only.
spec: hook_big, hook_say, seed, rounds[{label, task, say, time, thing, cols, rows, turn (s per turn), dir (1 clockwise), jitter, answer}], bonus_text."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, level_headline, level_pop, strip_on
from formats.xmas import _new, _circ, INK, RED, WHITE, GOLD, LW
from formats.snacks import PINK, CRUST

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
SPOTS = ((240, 66), (204, 92), (276, 92), (196, 134), (284, 134), (218, 166), (262, 166))      # ladybug, before its quarter turn

def cookie():
    im, d = _new(); _circ(d, 240, 240, 208, (222, 164, 96, 255), LW)
    for x, y in ((130, 210), (236, 250), (350, 200), (160, 330), (300, 346), (230, 150)): _circ(d, x, y, 30, (92, 48, 28, 255))
    b = Image.new('L', im.size, 255); bd = ImageDraw.Draw(b); q = ((300, 34, 62), (372, 74, 62), (432, 138, 62))
    for x, y, r in q: d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=INK)
    for x, y, r in q: bd.ellipse((x - r + 6, y - r + 6, x + r - 6, y + r - 6), fill=0)
    disc = Image.new('L', im.size, 0); ImageDraw.Draw(disc).ellipse((32, 32, 448, 448), fill=255)
    from PIL import ImageChops
    im.putalpha(ImageChops.multiply(ImageChops.multiply(im.getchannel('A'), b), disc)); return im

def clockface():
    im, d = _new(); _circ(d, 240, 240, 212, (60, 120, 230, 255), LW); _circ(d, 240, 240, 172, WHITE, 8)
    for k in range(12):
        a = math.pi * k / 6; r0 = 128 if k % 3 == 0 else 144
        d.line((240 + r0 * math.sin(a), 240 - r0 * math.cos(a), 240 + 160 * math.sin(a), 240 - 160 * math.cos(a)), fill=INK, width=15 if k % 3 == 0 else 8)
    return im

def clockhand():
    im, d = _new(); d.line((240, 278, 240, 96), fill=RED, width=24); _circ(d, 240, 240, 26, INK); return im

def leaf():
    im, d = _new(); _circ(d, 240, 240, 216, (150, 214, 110, 255), LW); _circ(d, 240, 240, 60, (120, 186, 84, 255)); return im

def ladybug():
    """facing right at the top of the leaf: clockwise = walking forward"""
    im, d = _new()
    for y in (74, 116, 158):
        d.line((150, y, 330, y), fill=INK, width=13)
    _circ(d, 240, 38, 36, INK)
    d.ellipse((172, 36, 308, 204), fill=(232, 44, 44, 255), outline=INK, width=10); d.line((240, 40, 240, 200), fill=INK, width=8)
    for x, y in SPOTS: _circ(d, x, y, 14, INK)
    # turn the bug on the spot so that its head points right
    bug = im.crop((120, 0, 360, 240)).rotate(-90, resample=Image.BICUBIC); out, _ = _new(); out.paste(bug, (120, 4), bug); return out

def pizza():
    im, d = _new(); d.pieslice((26, 26, 454, 454), -60, 270, fill=CRUST, outline=INK, width=LW); d.pieslice((66, 66, 414, 414), -60, 270, fill=(255, 208, 84, 255))
    for a in (0, 48, 96, 144, 192, 240): _circ(d, 240 + 116 * math.cos(math.radians(a - 28)), 240 + 116 * math.sin(math.radians(a - 28)), 32, (214, 52, 44, 255), 7)
    return im

def flower():
    im, d = _new()
    for k in range(5): a = 2 * math.pi * k / 5; _circ(d, 240 + 122 * math.sin(a), 240 - 122 * math.cos(a), 90, PINK if k else (150, 90, 240, 255), 10)
    _circ(d, 240, 240, 70, GOLD, 10); return im

THINGS = {'cookie': (None, cookie), 'clock': (clockface, clockhand), 'ladybug': (leaf, ladybug), 'pizza': (None, pizza), 'flower': (None, flower)}
_c = {}
def parts(thing, size):
    k = (thing, size)
    if k not in _c: _c[k] = [f and f().resize((size, size), Image.LANCZOS) for f in THINGS[thing]]
    return _c[k]

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, delay=0.1, min=2.4 if i == n - 1 else 1.4, pad=0.1))
    return segs

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.cells = []; ctx.pos = []; prev = None
    for rd in ctx.spec['rounds']:
        while True:   # another part of the board than the last answer
            x, y = r.randrange(rd['cols']), r.randrange(rd['rows']); zone = (int(3 * x / rd['cols']), int(3 * y / rd['rows']))
            if zone != (1, 1) and (prev is None or (zone[0] != prev[0] and zone[1] != prev[1])): break
        prev = zone; ctx.pos.append((x, y)); j = float(rd.get('jitter', 0))
        ctx.cells.append({(i, k): (r.uniform(0, 360), r.uniform(1 - j, 1 + j)) for k in range(rd['rows']) for i in range(rd['cols'])})
    print('spinodd odd cells (col,row)', [(x + 1, y + 1) for x, y in ctx.pos], '| spots per ladybug:', len(SPOTS), '| things:', [r_['cols'] * r_['rows'] for r_ in ctx.spec['rounds']])

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.6))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out.append((s['start'], 'ding', 0.9))
    return out

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; rev = s['kind'] == 'reveal'
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im)
    tt = t - next(x['start'] for x in ctx.tl if x.get('ri') == ri)
    cd = tuple(rd.get('card', (250, 250, 252))); board = Image.new('RGB', (GX1 - GX0, GY1 - GY0), cd)
    cw, ch = (GX1 - GX0) / rd['cols'], (GY1 - GY0) / rd['rows']; size = int(min(cw, ch) * .9); base, part = parts(rd['thing'], size); way = rd.get('dir', 1)
    def cell(x, y):
        a0, v = ctx.cells[ri][(x, y)]; w = way * (-1 if (x, y) == ctx.pos[ri] else 1)
        at = (int((x + .5) * cw - size / 2), int((y + .5) * ch - size / 2))
        if base: board.paste(base, at, base)
        p = part.rotate(-(a0 + w * v * 360 * tt / rd['turn']), resample=Image.BICUBIC); board.paste(p, at, p)      # PIL turns counterclockwise
    for q in ctx.cells[ri]:
        if q != ctx.pos[ri]: cell(*q)
    if rev: board = Image.blend(board, Image.new('RGB', board.size, cd), .72 * clamp01(lt / .25))
    cell(*ctx.pos[ri])
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=cd, outline=pal['acc'], width=7)
    im.paste(board, (GX0, GY0)); d = ImageDraw.Draw(im)
    if rev:
        ox, oy = ctx.pos[ri]; cx, cy = GX0 + (ox + .5) * cw, GY0 + (oy + .5) * ch; R = max(size * .62, 84) + min(cw, ch) * 1.6 * (1 - ease_out(lt / .35))
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(230, 30, 50), width=13)
        for k in range(2):        # arrow heads on the ring show which way it turns
            a = math.radians(-90 + 180 * k) - way * lt * 2.2; px, py = cx + R * math.cos(a), cy + R * math.sin(a); u = a - way * math.pi / 2; h = 34
            d.polygon([(px + h * math.cos(u), py + h * math.sin(u)), (px + h * math.cos(u + 2.3), py + h * math.sin(u + 2.3)), (px + h * math.cos(u - 2.3), py + h * math.sin(u - 2.3))], fill=(230, 30, 50), outline=(255, 255, 255), width=4)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (rd['answer'], 1 + .18 * math.exp(-lt * 7)) if rev else (level_headline(spec, ri, rd.get('find', 'WHICH ONE?')), level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=820); d = ImageDraw.Draw(im)
    if not rev:
        T = s['end'] - s['start']; rem = T - lt; cx, cy = W / 2, 1652
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
        if not strip_on(ctx, t): d.text((W / 2, 1785), "Pausing won't help!", font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else: d.text((W / 2, 1640), 'DID YOU FIND IT?', font=font('anton', 76), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    return im
