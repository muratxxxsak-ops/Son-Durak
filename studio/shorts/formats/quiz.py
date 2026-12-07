"""Trivia quiz with countdown. spec: hook, hook_say, questions[{q, say, options[3-4], answer, why?}], timer, outro, outro_say, bg_style"""
import math
from PIL import Image, ImageDraw
from engine import W, H, font, mix, clamp01, ease_out, ease_back, pill, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, progress, ring_timer, card, shake

def build(spec):
    L = spec.get('lang', 'tr'); T = float(spec.get('timer', 3))
    segs = [dict(kind='hook', say=spec.get('hook_say', spec['hook']), min=2.4, pad=0.3)]
    for i, q in enumerate(spec['questions']):
        segs.append(dict(kind='q', qi=i, say=q.get('say', q['q']), min=1.2, pad=0.2))
        segs.append(dict(kind='timer', qi=i, min=T, pad=0))
        ans = q['options'][q['answer']]
        rs = q.get('reveal_say') or ((('Cevap: ' if L == 'tr' else 'Answer: ') + ans) + ('. ' + q['why'] if q.get('why') else ''))
        segs.append(dict(kind='reveal', qi=i, say=rs, min=1.6, pad=0.35))
    segs.append(dict(kind='outro', say=spec.get('outro_say', spec['outro']), min=2.6, pad=0.6))
    return segs

def setup(ctx):
    pass

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'q': out.append((s['start'], 'whoosh', 0.8))
        if s['kind'] == 'timer':
            n = int(round(s['end'] - s['start']))
            for k in range(n): out.append((s['start'] + k, 'tick' if k % 2 == 0 else 'tock', 1.0))
        if s['kind'] == 'reveal': out.append((s['start'], 'ding', 0.9))
        if s['kind'] == 'hook': out.append((s['start'] + 0.05, 'boom', 0.7))
        if s['kind'] == 'outro': out.append((s['start'], 'reveal', 0.8))
    return out

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); pal = ctx.pal; spec = ctx.spec
    im = bg(ctx, t, spec.get('bg_style', 'blobs')); d = ImageDraw.Draw(im)
    n = len(spec['questions'])
    if s['kind'] == 'hook':
        sc = 0.82 + 0.18 * ease_back(lt / 0.45)
        if spec.get('hook_preview', True):  # s015 edit: big question top, the real challenge in the middle, hint below
            sp = text_sprite(spec.get('hook_big', '5/5?'), 'anton', 220, pal['acc'], 14)
            scaled_paste(im, sp, W / 2, 330, sc)
            q0 = spec['questions'][0]
            card(im, (70, 520, W - 70, 1000), pal['fg'], 48); d = ImageDraw.Draw(im)
            d.text((W / 2, 580), 'QUESTION 1', font=font('anton', 56), fill=pal['acc2'] if sum(pal['fg']) <= 400 else pal['bg1'], anchor='mm')
            text_block(d, q0['q'], 'archivo', W / 2, 790, 860, 330, pal['bg1'] if sum(pal['fg']) > 400 else pal['acc'], start=78)
            text_block(d, spec['hook'], 'archivo', W / 2, 1290, 920, 300, pal['fg'], start=84, stroke=6)
            return im
        sp = text_sprite(spec.get('hook_big', '5/5?'), 'anton', 330, pal['acc'], 14)
        scaled_paste(im, sp, W / 2, 700, sc)
        text_block(d, spec['hook'], 'archivo', W / 2, 1150, 920, 420, pal['fg'], start=96, stroke=6)
        return im
    if s['kind'] == 'outro':
        sc = ease_back(lt / 0.5)
        sp = text_sprite(spec.get('outro_big', '?/' + str(n)), 'anton', 300, pal['acc'], 14)
        scaled_paste(im, sp, W / 2, 720, sc)
        text_block(d, spec['outro'], 'archivo', W / 2, 1180, 920, 400, pal['fg'], start=88, stroke=6)
        return im
    qi = s['qi']; q = spec['questions'][qi]
    progress(d, ctx, qi, n, y=170)
    d.text((W / 2, 260), (f"SORU {qi + 1}" if spec.get('lang', 'tr') == 'tr' else f"QUESTION {qi + 1}"), font=font('anton', 64), fill=pal['acc'], anchor='mm')
    # question card
    qs = s['start'] if s['kind'] == 'q' else [x for x in ctx.tl if x['kind'] == 'q' and x['qi'] == qi][0]['start']
    ap = ease_out((t - qs) / 0.35)
    y_off = (1 - ap) * 120
    card(im, (70, 330 + y_off, W - 70, 820 + y_off), pal['fg'], 48)
    d = ImageDraw.Draw(im)
    text_block(d, q['q'], 'archivo', W / 2, 575 + y_off, 860, 420, pal['bg1'] if sum(pal['fg']) > 400 else pal['acc'], start=82)
    # options
    opts = q['options']; oy0 = 900; oh = 150; gap = 34
    letters = 'ABCD'
    for k, o in enumerate(opts):
        dl = (t - qs - 0.25 - 0.12 * k)
        if dl < 0: continue
        a = ease_back(dl / 0.3)
        y = oy0 + k * (oh + gap); x0 = 90 + (1 - a) * 400; x1 = W - 90 + (1 - a) * 400
        fill = mix(pal['bg1'], (0, 0, 0), 0.25); txtc = pal['fg']; outline = pal['fg']
        if s['kind'] == 'reveal':
            if k == q['answer']:
                fill = (34, 197, 94); outline = (255, 255, 255)
            else:
                fill = mix(fill, (60, 60, 60), 0.5); txtc = mix(pal['fg'], (110, 110, 110), 0.6)
        if s['kind'] == 'reveal' and k == q['answer']:
            pulse = 1 + 0.04 * math.sin(lt * 14) * max(0, 1 - lt)
            cx = (x0 + x1) / 2; hw = (x1 - x0) / 2 * pulse
            pill(d, (cx - hw, y - 4 * pulse, cx + hw, y + oh + 4 * pulse), fill=fill, outline=outline, width=6)
        else:
            pill(d, (x0, y, x1, y + oh), fill=fill, outline=outline, width=5)
        d.ellipse((x0 + 22, y + 22, x0 + 22 + oh - 44, y + oh - 22), fill=pal['acc'])
        d.text((x0 + 22 + (oh - 44) / 2, y + oh / 2), letters[k], font=font('anton', 64), fill=(0, 0, 0), anchor='mm')
        f = font('archivo', 64)
        while d.textlength(o, font=f) > (x1 - x0 - oh - 60) and f.size > 30: f = font('archivo', f.size - 4)
        d.text((x0 + oh + 10, y + oh / 2), o, font=f, fill=txtc, anchor='lm')
    if s['kind'] == 'timer':
        T = s['end'] - s['start']; rem = T - lt
        ox, oy = shake(t, 5 if rem < 1.2 else 0)
        ring_timer(d, W / 2 + ox, 1640 + oy, 105, rem / T, pal['acc2'] if rem > 1 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.3), 20, int(math.ceil(rem)), fill=pal['fg'])
    elif s['kind'] == 'reveal':
        caption(ctx, im, t, cy=1650, size=74, fill=pal['fg'], hi=pal['acc'])
    elif s['kind'] == 'q':
        pass
    return im
