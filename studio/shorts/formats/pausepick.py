"""Pause-the-video picker "Pause to reveal your 2027" (26 Dec 2026, new interactive format).
Each round flips through a shuffled deck of cards about 7 times a second; the viewer pauses to "draw" one and comments the results.
No answer screens. The deck is reshuffled every pass (seeded), so no result is favoured on purpose.
The board colour stays constant while the cards flip: only the picture and its name change, there is no full-screen flashing.
Pictures: Noto Emoji (Google, Apache-2.0), pre-rendered in brand/emoji/<name>.png.
spec: hook_big, hook_say, seed, rounds[{label, task, say, time, card, items[[emoji, text], ..]}], end_line"""
import math, os, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, text_sprite, scaled_paste, seg_at
from formats.common import bg, progress, level_pop

BX0, BX1, BY0, BY1 = 90, W - 90, 470, 1500
HOLD = 4 / 30      # seconds per card
EMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'emoji')

def build(spec):
    return [dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('time', 4.5)), pad=0) for i, rd in enumerate(spec['rounds'])]

def setup(ctx):
    r = random.Random(ctx.spec.get('seed', 1)); ctx.cards = []; ctx.order = []
    for rd, s in zip(ctx.spec['rounds'], ctx.tl):
        deck = []
        for emo, txt in rd['items']:
            im = Image.new('RGB', (BX1 - BX0, BY1 - BY0), tuple(rd['card'])); d = ImageDraw.Draw(im); cx = im.width / 2
            e = Image.open(os.path.join(EMO, emo + '.png')).convert('RGBA'); im.paste(e, (int(cx - e.width / 2), 200), e)
            size = 150; f = font('anton', size)
            while d.textlength(txt, font=f) > im.width - 90: size -= 4; f = font('anton', size)
            d.text((cx, 850), txt, font=f, fill=(24, 20, 44), anchor='mm'); deck.append(im)
        n = int(math.ceil((s['end'] - s['start']) / HOLD)) + 1; seq = []
        while len(seq) < n:
            p = list(range(len(deck))); r.shuffle(p)
            if seq and p[0] == seq[-1]: p = p[1:] + p[:1]
            seq += p
        ctx.cards.append(deck); ctx.order.append(seq)

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['ri']: out += [(s['start'], 'whoosh', 0.7), (s['start'], 'ding', 0.5)]
        k = 1
        while s['start'] + k * HOLD * 2 < s['end']: out.append((s['start'] + k * HOLD * 2, 'tick' if k % 2 else 'tock', 0.35)); k += 1
    return out

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im); T = s['end'] - s['start']; card = tuple(rd['card'])
    k = min(int(lt / HOLD + 1e-6), len(ctx.order[ri]) - 1)
    d.rounded_rectangle((BX0 - 18, BY0 - 18, BX1 + 18, BY1 + 18), radius=34, fill=card, outline=pal['acc'], width=12)
    im.paste(ctx.cards[ri][ctx.order[ri][k]], (BX0, BY0)); d = ImageDraw.Draw(im)
    sp = text_sprite(rd['task'], 'archivo', 58, (255, 255, 255), 0); w = sp.width / 2 + 26
    d.rounded_rectangle((W / 2 - w, BY0 + 34, W / 2 + w, BY0 + 134), radius=50, fill=(24, 20, 44)); d.text((W / 2, BY0 + 84), rd['task'], font=font('archivo', 58), fill=(255, 255, 255), anchor='mm')
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2, 222), rd['label'], font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    sp = text_sprite(spec['hook_big'] if ri == 0 else 'PAUSE AGAIN!', 'anton', 104, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 345, level_pop(spec, lt), maxw=900); d = ImageDraw.Draw(im)
    # pause button + shrinking time bar
    p = 1 + 0.06 * math.sin(t * 9); cy = 1622; r = 62 * p
    f = font('anton', 64); tw = d.textlength('TAP TO PAUSE', font=f); x = W / 2 - (tw + 150) / 2 + 62
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=(230, 25, 45), outline=(255, 255, 255), width=6)
    for q in (-20, 8): d.rectangle((x + q, cy - 26, x + q + 13, cy + 26), fill=(255, 255, 255))
    d.text((x + 88, cy), 'TAP TO PAUSE', font=f, fill=pal['fg'], anchor='lm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    fr = clamp01(1 - lt / T); d.rounded_rectangle((BX0, 1535, BX1, 1551), radius=8, fill=mix(pal['bg1'], (0, 0, 0), .35)); d.rounded_rectangle((BX0, 1535, BX0 + max(16, (BX1 - BX0) * fr), 1551), radius=8, fill=pal['acc'])
    if ri == len(spec['rounds']) - 1 and lt >= 2.85:
        d.text((W / 2, 1785), spec['end_line'], font=font('archivo', 50), fill=pal['acc'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['acc']))
    return im
