"""Memory game "One of These Will Vanish" (24 Dec 2026, new eye/attention format).
A board of drawn objects is shown, a gift-wrap door closes and opens again, one object is gone. What was it?
Early levels leave a '?' hole, later levels (shuffle: true) also move everything around, so there is no gap to look at.
levels_mode only. spec: hook_big, hook_say, seed, rounds[{label, task, say, items:[formats/xmas.py kinds], gone, shuffle, layout:[row lengths],
after:[row lengths] (shuffle only), show, time}], bonus_text. bonus answer = top-left object of the last level before the shuffle (printed by setup)."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_in_out, ease_back, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, shake, level_headline, level_pop, strip_on
from formats import xmas

GX0, GX1, GY0, GY1 = 60, W - 60, 420, 1545
BW, BH = GX1 - GX0, GY1 - GY0
CLOSE = 0.3

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='show', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['show']), pad=0))
        segs.append(dict(kind='close', ri=i, min=CLOSE + 0.1, pad=0))
        segs.append(dict(kind='guess', ri=i, say=rd.get('ask_say'), delay=0.1, min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=rd.get('found_say'), delay=0.1, min=2.4 if i == n - 1 else 1.15, pad=0.15))
    return segs

def cells(layout):
    out = []; ch = BH / len(layout); size = min(ch, BW / max(layout)) * 0.86
    for j, n in enumerate(layout):
        for i in range(n): out.append(((i + .5) * BW / n if n == max(layout) else BW / 2 + (i - (n - 1) / 2) * BW / max(layout), (j + .5) * ch))
    return out, size

def board(items, pos, size, card, hole=None):
    im = Image.new('RGB', (BW, BH), card); d = ImageDraw.Draw(im)
    for it, (x, y) in zip(items, pos):
        r = size * .54; d.ellipse((x - r, y - r, x + r, y + r), fill=mix(card, (0, 0, 0), .06))
        if it == hole:
            for k in range(16): d.arc((x - r, y - r, x + r, y + r), k * 22.5, k * 22.5 + 12, fill=(230, 30, 50), width=9)
            d.text((x, y), '?', font=font('anton', int(size * .7)), fill=(230, 30, 50), anchor='mm')
        else:
            sp = xmas.sprite(it, False, size); im.paste(sp, (int(x - size / 2), int(y - size / 2)), sp)
    return im

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.boards = []
    for rd in ctx.spec['rounds']:
        items = list(rd['items']); gone = rd['gone']; assert gone in items and len(set(items)) == len(items) == sum(rd['layout'])
        while True:
            r.shuffle(items)
            if items[0] != gone: break
        pos, size = cells(rd['layout']); card = tuple(rd.get('card', (250, 250, 252)))
        before = board(items, pos, size, card)
        if rd.get('shuffle'):
            left = [x for x in items if x != gone]; pos2, size2 = cells(rd['after']); assert len(pos2) == len(left)
            while True:      # nobody keeps its old index, so the gap cannot be guessed from the layout
                r.shuffle(left)
                if all(a != b for a, b in zip(left, items)): break
            after = board(left, pos2, min(size, size2), card)
        else: after = board(items, pos, size, card, hole=gone)
        ctx.boards.append((before, after, items))
        print('level', len(ctx.boards), 'gone:', gone, '| top left before:', items[0], '| board:', items)

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'show' and s['ri']: out.append((s['start'], 'pop', 0.9))
        if s['kind'] == 'close': out += [(s['start'], 'whoosh', 0.8), (s['end'], 'swoosh_up', 0.9)]
        if s['kind'] in ('show', 'guess'):
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.6 if s['kind'] == 'show' else 0.9))
        if s['kind'] == 'reveal': out.append((s['start'], 'ding', 0.9))
    return out

_door = {}
def door(im, k):
    """gift wrap in two halves; k = 0 open, 1 closed"""
    if k <= 0: return
    if 'd' not in _door:
        p = Image.new('RGB', (BW, BH), (206, 26, 44)); d = ImageDraw.Draw(p)
        for i in range(-12, 24): d.line((i * 90, 0, i * 90 - 600, BH), fill=(228, 60, 74), width=26)
        d.rectangle((BW / 2 - 46, 0, BW / 2 + 46, BH), fill=(255, 208, 60)); d.rectangle((0, BH / 2 - 46, BW, BH / 2 + 46), fill=(255, 208, 60))
        for s in (-1, 1): d.polygon([(BW / 2, BH / 2), (BW / 2 + s * 210, BH / 2 - 130), (BW / 2 + s * 200, BH / 2 + 100)], fill=(255, 226, 110), outline=(150, 100, 10), width=9)
        d.ellipse((BW / 2 - 54, BH / 2 - 54, BW / 2 + 54, BH / 2 + 54), fill=(255, 226, 110), outline=(150, 100, 10), width=9)
        _door['d'] = p
    p = _door['d']; w = int(BW / 2 * k)
    if w < 1: return
    im.paste(p.crop((BW // 2 - w, 0, BW // 2, BH)), (GX0, GY0)); im.paste(p.crop((BW // 2, 0, BW // 2 + w, BH)), (GX1 - w, GY0))

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; before, after, _ = ctx.boards[ri]
    im = bg(ctx, t, spec.get('bg_style', 'snow')); d = ImageDraw.Draw(im); T = s['end'] - s['start']; card = tuple(rd.get('card', (250, 250, 252)))
    d.rounded_rectangle((GX0 - 16, GY0 - 16, GX1 + 16, GY1 + 16), radius=26, fill=card, outline=pal['acc'], width=7)
    b = before if s['kind'] in ('show', 'close') else after
    if s['kind'] == 'reveal': b = Image.blend(after, Image.new('RGB', after.size, card), 0.7 * clamp01(lt / 0.2))
    im.paste(b, (GX0, GY0))
    if s['kind'] == 'close': door(im, ease_in_out(lt / CLOSE))
    if s['kind'] == 'guess': door(im, 1 - ease_in_out(lt / CLOSE))
    if s['kind'] == 'reveal':
        cx, cy = W / 2, (GY0 + GY1) / 2; R = 300 * ease_back(lt / 0.3); d = ImageDraw.Draw(im)
        if R > 2: d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255), outline=(230, 30, 50), width=14)
        scaled_paste(im, xmas.sprite(rd['gone'], False, 440), cx, cy, ease_back(clamp01(lt / 0.35)))
    d = ImageDraw.Draw(im)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    if s['kind'] == 'reveal': txt, sc = xmas.NAMES[rd['gone']] + '!', 1 + .18 * math.exp(-lt * 7)
    elif s['kind'] == 'guess': txt, sc = "WHAT'S MISSING?", 1 + .16 * math.exp(-lt * 7)
    else: txt, sc = level_headline(spec, ri, 'MEMORIZE!'), level_pop(spec, lt if s['kind'] == 'show' else 9)
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, sc, maxw=860); d = ImageDraw.Draw(im)
    if s['kind'] in ('show', 'guess'):
        rem = T - lt; hot = s['kind'] == 'guess' and rem < 1.2; ox, oy = shake(t, 5 if hot else 0); cx, cy = W / 2 + ox, 1652 + oy
        d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, cx, cy, 68, rem / T, (255, 60, 60) if hot else pal['acc'], mix(pal['bg1'], (0, 0, 0), 0.1), 15, int(math.ceil(rem)))
    elif s['kind'] == 'reveal':
        d.text((W / 2, 1640), 'DID YOU REMEMBER?', font=font('anton', 76), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    return im
