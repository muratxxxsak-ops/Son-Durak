"""Pause-at-the-right-moment game "Pause to fix the panda" (31 Dec 2026, new interactive format).
Every frame shows its own live score (0-100), so the paused frame IS the result; the viewer adds up 4 rounds.
The motion runs on whole frames, so a perfect 100 frame really exists in every pass (checked in setup).
Pictures: Noto Emoji (Google, Apache-2.0), pre-rendered in brand/emoji/<name>.png.
spec: hook_big, hook_say, rounds[{label, task, goal, mode, say, time, card, period?, emoji?}], end_line
modes: halves (2 slices slide apart), slices (3 slices, bottom one 3x faster), dial (needle to the star), watch (stop at 10.00, one chance)"""
import math, os
from PIL import Image, ImageDraw
from engine import FPS, auto_stroke, W, H, font, mix, clamp01, text_sprite, scaled_paste, seg_at
from formats.common import bg, progress, level_pop

BX0, BX1, BY0, BY1 = 90, W - 90, 440, 1500
BW, BH = BX1 - BX0, BY1 - BY0
CX, CY, INK = BW // 2, 440, (24, 20, 44)
EMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'emoji')
_e = {}

def emo(name, size):
    if (name, size) not in _e: _e[(name, size)] = Image.open(os.path.join(EMO, name + '.png')).convert('RGBA').resize((size, size), Image.LANCZOS)
    return _e[(name, size)]

def state(rd, n):
    """motion values and score of frame n of a round"""
    m = rd['mode']; p = rd.get('period', 72)
    if m == 'halves': x = 330 * math.cos(2 * math.pi * n / p); v = [x, -x]; off = abs(x) / 330
    elif m == 'slices':
        a = 2 * math.pi * n / p; v = [300 * math.cos(a), -200 * math.cos(a), 300 * math.cos(3 * a)]; off = max(abs(x) for x in v) / 300
    elif m == 'dial':
        v = (90 + 360 * n / p) % 360; off = min(v, 360 - v) / 90
    else: v = rd['start'] + n / FPS; off = abs(v - 10) / 0.5
    return v, int(math.floor(100 * (1 - clamp01(off)) + 1e-6))

def build(spec):
    return [dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0) for i, rd in enumerate(spec['rounds'])]

def frame_no(s, t): return max(0, int(round(t * FPS)) - int(math.ceil(s['start'] * FPS - 1e-6)))

def setup(ctx):
    for s in ctx.tl:
        rd = ctx.spec['rounds'][s['ri']]; N = int((s['end'] - s['start']) * FPS)
        hits = [n for n in range(N) if state(rd, n)[1] == 100]; print(rd['mode'], 'perfect frames', hits); assert hits

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        rd = ctx.spec['rounds'][s['ri']]
        if s['ri']: out += [(s['start'], 'whoosh', 0.7), (s['start'], 'ding', 0.4)]
        N = int((s['end'] - s['start']) * FPS)
        for n in range(N):
            if state(rd, n)[1] == 100: out.append((s['start'] + n / FPS, 'pop', 0.8))
            elif rd['mode'] == 'watch' and n % 15 == 0: out.append((s['start'] + n / FPS, 'tick' if n % 30 else 'tock', 0.7))
    return out

def star(d, x, y, r, fill):
    d.polygon([(x + (r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / 5)) for k in range(10)], fill=fill, outline=INK, width=6)

def board(rd, n):
    im = Image.new('RGB', (BW, BH), tuple(rd['card'])); d = ImageDraw.Draw(im); v, sc = state(rd, n); m = rd['mode']
    if m in ('halves', 'slices'):
        e = emo(rd['emoji'], 540); k = len(v); h = 540 // k
        d.rounded_rectangle((CX - 285, CY - 285, CX + 285, CY + 285), radius=60, outline=mix(tuple(rd['card']), INK, .35), width=8)
        for i, x in enumerate(v):
            part = e.crop((0, i * h, 540, (i + 1) * h)); im.paste(part, (int(round(CX - 270 + x)), CY - 270 + i * h), part)
    elif m == 'dial':
        d.ellipse((CX - 300, CY - 300, CX + 300, CY + 300), fill=(255, 255, 255), outline=INK, width=14)
        for a in range(0, 360, 15):
            q = math.radians(a); d.line((CX + 255 * math.sin(q), CY - 255 * math.cos(q), CX + 282 * math.sin(q), CY - 282 * math.cos(q)), fill=INK, width=8)
        d.pieslice((CX - 240, CY - 240, CX + 240, CY + 240), -100, -80, fill=(255, 214, 90)); star(d, CX, CY - 262, 72, (255, 196, 0))
        q = math.radians(v); d.line((CX - 60 * math.sin(q), CY + 60 * math.cos(q), CX + 215 * math.sin(q), CY - 215 * math.cos(q)), fill=(230, 30, 50), width=24)
        d.ellipse((CX - 34, CY - 34, CX + 34, CY + 34), fill=INK)
    else:
        d.rounded_rectangle((CX - 50, CY - 372, CX + 50, CY - 290), radius=16, fill=INK); d.ellipse((CX - 310, CY - 310, CX + 310, CY + 310), fill=(255, 255, 255), outline=INK, width=22)
        fr = (v % 10) / 10 if v < 10 else (v - 10) / 10
        d.arc((CX - 270, CY - 270, CX + 270, CY + 270), -90, -90 + 360 * max(fr, .003), fill=(230, 30, 50), width=26)
        d.text((CX, CY), f'{v:.2f}', font=font('anton', 210), fill=(0, 150, 80) if sc == 100 else INK, anchor='mm')
    col = (0, 150, 80) if sc == 100 else ((225, 130, 0) if sc >= 70 else (205, 40, 60))
    d.rounded_rectangle((CX - 300, 800, CX + 300, 1020), radius=44, fill=col)
    d.text((CX, 838), 'PERFECT!' if sc == 100 else 'YOUR SCORE', font=font('archivo', 40), fill=(255, 255, 255), anchor='mm')
    d.text((CX, 936), str(sc), font=font('anton', 150), fill=(255, 255, 255), anchor='mm')
    return im

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im); T = s['end'] - s['start']
    d.rounded_rectangle((BX0 - 18, BY0 - 18, BX1 + 18, BY1 + 18), radius=34, fill=tuple(rd['card']), outline=pal['acc'], width=12)
    im.paste(board(rd, frame_no(s, t)), (BX0, BY0)); d = ImageDraw.Draw(im)
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 56), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    sp = text_sprite(rd['goal'], 'anton', 104, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, level_pop(spec, lt), maxw=940); d = ImageDraw.Draw(im)
    cy = 1622; r = 62 * (1 + 0.06 * math.sin(t * 9)); f = font('anton', 64); tw = d.textlength('TAP TO PAUSE', font=f); x = W / 2 - (tw + 150) / 2 + 62
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=(230, 25, 45), outline=(255, 255, 255), width=6)
    for q in (-20, 8): d.rectangle((x + q, cy - 26, x + q + 13, cy + 26), fill=(255, 255, 255))
    d.text((x + 88, cy), 'TAP TO PAUSE', font=f, fill=pal['fg'], anchor='lm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    fr = clamp01(1 - lt / T); d.rounded_rectangle((BX0, 1535, BX1, 1551), radius=8, fill=mix(pal['bg1'], (0, 0, 0), .35)); d.rounded_rectangle((BX0, 1535, BX0 + max(16, (BX1 - BX0) * fr), 1551), radius=8, fill=pal['acc'])
    if ri == len(spec['rounds']) - 1 and lt >= 2.85:
        d.text((W / 2, 1785), spec['end_line'], font=font('archivo', 50), fill=pal['acc'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['acc']))
    return im
