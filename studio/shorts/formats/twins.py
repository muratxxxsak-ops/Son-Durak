"""Find the twins (30 Dec 2026, new eye/attention format): every monster in the grid is different, except two identical twins.
A monster = 6 traits (color, body, eyes, top, mouth, pattern). All trait sets in a grid are distinct, checked in code, so exactly
one pair matches. Later levels use fewer colors and more near-twins (one or two traits away from the real twins). levels_mode only.
spec: hook_big, hook_say, seed, rounds[{label, task, say, time, cols, rows, colors (how many body colors), near (near-twin count)}],
      bonus_text. The number of one-eyed monsters per level is printed at setup (bonus answer)."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, level_headline, level_pop, strip_on

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
INK = (40, 24, 50, 255); WHITE = (255, 255, 255, 255)
COLORS = [(150, 92, 236), (64, 190, 110), (255, 138, 48), (58, 152, 245), (250, 92, 150), (250, 200, 50)]
SIZES = dict(body=4, eyes=3, top=4, mouth=4, pat=3)       # number of versions of each trait
S = 480

def _circ(d, x, y, r, fill, w=0): d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=INK if w else None, width=w)

_c = {}
def monster(m, size):
    if (m, size) in _c: return _c[(m, size)]
    color, body, eyes, top, mouth, pat = m; col = COLORS[color] + (255,); dark = mix(COLORS[color], (0, 0, 0), .32) + (255,); LW = 13
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # top (behind the body)
    if top == 0:
        for s in (-1, 1): d.polygon([(240 + s * 60, 150), (240 + s * 150, 175), (240 + s * 150, 30)], fill=(255, 244, 214, 255), outline=INK, width=LW)
    elif top == 1:
        for s in (-1, 1): d.line((240 + s * 50, 150, 240 + s * 95, 55), fill=INK, width=14); _circ(d, 240 + s * 95, 50, 32, (235, 40, 60, 255), 11)
    elif top == 2:
        for s in (-1, 1): _circ(d, 240 + s * 128, 118, 62, col, LW); _circ(d, 240 + s * 128, 118, 28, dark)
    else:
        for k in (-2, -1, 0, 1, 2): d.polygon([(240 + k * 44 - 32, 150), (240 + k * 44 + 32, 150), (240 + k * 58, 30 + abs(k) * 16)], fill=dark, outline=INK, width=9)
    # body, through a mask so that the pattern stays inside
    box = [(56, 96, 424, 452), (66, 110, 414, 450), (112, 84, 368, 456), (40, 96, 440, 450)][body]
    mask = Image.new('L', (S, S), 0); md = ImageDraw.Draw(mask)
    def shape(dr, g, f):
        x0, y0, x1, y1 = box; b = (x0 + g, y0 + g, x1 - g, y1 - g)
        if body == 0: dr.ellipse(b, fill=f)
        elif body == 1: dr.rounded_rectangle(b, 54 - g, fill=f)
        elif body == 2: dr.rounded_rectangle(b, 128 - g, fill=f)
        else: dr.polygon([(240, y0 + g * 1.4), (x1 - g * 1.5, y1 - g), (x0 + g * 1.5, y1 - g)], fill=f); dr.ellipse((130 + g, y0 + g, 350 - g, y0 + 220 - g), fill=f)
    shape(d, 0, INK); shape(d, LW, col); shape(md, LW, 255)
    p = Image.new('RGBA', (S, S), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
    if pat == 1:
        for x, y, r in ((120, 390, 30), (190, 425, 22), (290, 420, 30), (364, 380, 26), (140, 168, 18), (340, 168, 18)): _circ(pd, x, y, r, dark)
    elif pat == 2:
        for y in (372, 418): pd.rectangle((0, y, S, y + 22), fill=dark)
    a = Image.new('L', (S, S), 0); a.paste(p.getchannel('A'), (0, 0), mask); im.paste(p, (0, 0), a)
    # eyes
    ex = {0: [(240, 215, 66)], 1: [(182, 215, 48), (298, 215, 48)], 2: [(160, 226, 37), (240, 200, 40), (320, 226, 37)]}[eyes]
    for x, y, r in ex: _circ(d, x, y, r, WHITE, 10); _circ(d, x, y + 5, r * .46, INK)
    # mouth
    if mouth == 0: d.arc((178, 262, 302, 350), 15, 165, fill=INK, width=15)
    elif mouth == 1:
        d.rounded_rectangle((168, 294, 312, 350), 14, fill=WHITE, outline=INK, width=10)
        for x in (204, 240, 276): d.line((x, 296, x, 348), fill=INK, width=8)
    elif mouth == 2: d.ellipse((206, 288, 274, 358), fill=INK)
    else: d.chord((176, 254, 304, 358), 0, 180, fill=INK); d.ellipse((212, 320, 268, 384), fill=(255, 96, 130, 255), outline=INK, width=8)
    _c[(m, size)] = im.resize((size, size), Image.LANCZOS); return _c[(m, size)]

def diff(a, b): return sum(x != y for x, y in zip(a, b))

def make_level(rd, r, prev):
    n = rd['cols'] * rd['rows']; cols = r.sample(range(len(COLORS)), rd['colors']); vals = list(SIZES.values())
    rnd = lambda: (r.choice(cols),) + tuple(r.randrange(v) for v in vals)
    twin = rnd(); mons = [twin]; near = 0
    while near < rd.get('near', 0):                       # near-twins: exactly one trait changed
        k = r.randrange(1, 6); m = list(twin); m[k] = r.choice([v for v in range(vals[k - 1]) if v != twin[k]]); m = tuple(m)
        if m not in mons: mons.append(m); near += 1
    while len(mons) < n - 1:
        m = rnd()
        if m not in mons and diff(m, twin) >= rd.get('mind', 2): mons.append(m)
    while True:                                          # twins never touch, and never sit where the last ones were
        a, b = r.sample(range(n), 2); pa, pb = divmod(a, rd['cols']), divmod(b, rd['cols'])
        far = max(abs(pa[0] - pb[0]), abs(pa[1] - pb[1])) >= 2
        if far and not ({pa, pb} & prev): break
    rest = mons[1:]; r.shuffle(rest); grid = [None] * n; grid[a] = grid[b] = twin
    for i in range(n):
        if grid[i] is None: grid[i] = rest.pop()
    pairs = [(i, j) for i in range(n) for j in range(i) if grid[i] == grid[j]]
    assert pairs == [(max(a, b), min(a, b))], pairs
    return grid, sorted((a, b)), {pa, pb}

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, delay=0.1, min=2.4 if i == n - 1 else 1.25, pad=0.1))
    return segs

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.grids = []; ctx.tw = []; prev = set()
    for rd in ctx.spec['rounds']:
        g, ab, last = make_level(rd, r, prev); prev = last | (prev if len(prev) < 4 else set()); ctx.grids.append(g); ctx.tw.append(ab)
    print('twins at (col,row)', [[(k % rd['cols'] + 1, k // rd['cols'] + 1) for k in ab] for rd, ab in zip(ctx.spec['rounds'], ctx.tw)],
          '| one-eyed per level', [sum(m[2] == 0 for m in g) for g in ctx.grids])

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
    im = bg(ctx, t, spec.get('bg_style', 'grid')); d = ImageDraw.Draw(im); cd = tuple(rd.get('card', (250, 250, 252)))
    board = Image.new('RGB', (GX1 - GX0, GY1 - GY0), cd); cw, ch = (GX1 - GX0) / rd['cols'], (GY1 - GY0) / rd['rows']; size = int(min(cw, ch) * .88)
    def cell(k):
        x, y = k % rd['cols'], k // rd['cols']; hop = 5 * math.sin(t * 5 + k * 1.7) - (26 * abs(math.sin(lt * 8)) if rev and k in ctx.tw[ri] else 0)
        sp = monster(ctx.grids[ri][k], size); board.paste(sp, (int((x + .5) * cw - size / 2), int((y + .5) * ch - size / 2 + hop)), sp)
    for k in range(len(ctx.grids[ri])):
        if not (rev and k in ctx.tw[ri]): cell(k)
    if rev:
        board = Image.blend(board, Image.new('RGB', board.size, cd), .66 * clamp01(lt / .2))
        for k in ctx.tw[ri]: cell(k)
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=cd, outline=pal['acc'], width=7)
    im.paste(board, (GX0, GY0)); d = ImageDraw.Draw(im)
    if rev:
        for k in ctx.tw[ri]:
            cx, cy = GX0 + (k % rd['cols'] + .5) * cw, GY0 + (k // rd['cols'] + .5) * ch; R = size * .58 + min(cw, ch) * 1.2 * (1 - ease_out(lt / .3))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(230, 30, 50), width=13)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (rd.get('answer', 'TWINS!'), 1 + .18 * math.exp(-lt * 7)) if rev else (level_headline(spec, ri, 'FIND THE TWINS'), level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=820); d = ImageDraw.Draw(im)
    if not rev:
        T = s['end'] - s['start']; rem = T - lt; cx, cy = W / 2, 1652
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
        if not strip_on(ctx, t) and not (t < 5.1 and spec.get('prev_bonus')): d.text((W / 2, 1785), 'Only 2 are the same', font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else: d.text((W / 2, 1640), 'DID YOU FIND THEM?', font=font('anton', 76), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    return im
