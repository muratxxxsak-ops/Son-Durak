"""Text-message story. spec: contact, status, hook, hook_say, messages[{from: me|them, text, say?}], end_text, end_say,
voice_me, voice_them, glitch_from (index), ui (palette-like dict optional), time_label"""
BRAND_POS = None  # mascot would distract here
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from engine import W, H, font, mix, clamp01, ease_out, ease_back, text_block, wrap, caption

UI_THEMES = {
    'dark':  dict(bg=(12, 19, 26), head=(30, 42, 50), me=(0, 95, 80), them=(36, 48, 56), txt=(235, 240, 240), sub=(140, 155, 160), acc=(0, 200, 150)),
    'imsg':  dict(bg=(0, 0, 0), head=(22, 22, 24), me=(10, 132, 255), them=(38, 38, 41), txt=(255, 255, 255), sub=(140, 140, 146), acc=(10, 132, 255)),
    'light': dict(bg=(236, 229, 221), head=(245, 245, 245), me=(220, 248, 198), them=(255, 255, 255), txt=(20, 20, 20), sub=(110, 110, 110), acc=(37, 160, 100)),
    'red':   dict(bg=(18, 6, 8), head=(40, 12, 16), me=(120, 20, 30), them=(45, 25, 28), txt=(245, 230, 230), sub=(160, 120, 120), acc=(255, 70, 70)),
}
FS = 50; PADX = 34; PADY = 24; MAXW = 700; GAP = 22; TOP = 250; BOTTOM = 1640

def build(spec):
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.3)]
    for i, m in enumerate(spec['messages']):
        v = spec.get('voice_me') if m['from'] == 'me' else spec.get('voice_them')
        if m['from'] == 'them': segs.append(dict(kind='typing', mi=i, min=m.get('typing', 1.0), pad=0))
        segs.append(dict(kind='msg', mi=i, say=m.get('say', m['text']), voice=v, min=1.2, pad=m.get('pause', 0.45),
                         rate=m.get('rate', spec.get('rate', '+0%'))))
    segs.append(dict(kind='end', say=spec.get('end_say'), voice=spec.get('voice_narr', spec.get('voice_me')), min=3.0, pad=0.8))
    return segs

def setup(ctx):
    ctx.ui = dict(UI_THEMES[ctx.spec.get('ui', 'dark')])
    f = font('inter_semi', FS); d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    ctx.bubbles = []
    for m in ctx.spec['messages']:
        lines = wrap(m['text'], f, MAXW - 2 * PADX, d)
        w = max(d.textlength(l, font=f) for l in lines) + 2 * PADX
        h = len(lines) * FS * 1.25 + 2 * PADY
        ctx.bubbles.append(dict(lines=lines, w=max(w, 140), h=h, big=m.get('big', False)))
    ctx.msg_start = {s['mi']: s['start'] for s in ctx.tl if s['kind'] == 'msg'}
    ctx.typing = {s['mi']: (s['start'], s['end']) for s in ctx.tl if s['kind'] == 'typing'}

def sfx(ctx):
    out = []
    for s in ctx.tl:
        if s['kind'] == 'msg':
            out.append((s['start'], 'msg' if ctx.spec['messages'][s['mi']]['from'] == 'them' else 'pop', 0.7))
        if s['kind'] == 'hook': out.append((s['start'], 'boom', 0.5))
        if s['kind'] == 'end': out.append((s['start'], 'boom', 0.8))
        if s['kind'] == 'msg' and s['mi'] == ctx.spec.get('glitch_from', 999): out.append((s['start'], 'buzz', 0.5))
    return out

def chat_frame(ctx, t, glitch=0.0):
    ui = ctx.ui; spec = ctx.spec
    im = Image.new('RGB', (W, H), ui['bg']); d = ImageDraw.Draw(im)
    # subtle wallpaper dots
    for y in range(TOP, H, 90):
        for x in range(30 + (y // 90 % 2) * 45, W, 90):
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=mix(ui['bg'], ui['txt'], 0.05))
    # visible messages
    shown = [i for i, st in ctx.msg_start.items() if st <= t]
    typing_i = None
    for i, (a, b) in ctx.typing.items():
        if a <= t < b: typing_i = i
    total_h = sum(ctx.bubbles[i]['h'] + GAP for i in shown) + (110 if typing_i is not None else 0)
    # smooth scroll
    over = max(0, TOP + total_h - BOTTOM)
    if shown:
        last = max(shown); age = t - ctx.msg_start[last]
        prev_over = max(0, TOP + total_h - ctx.bubbles[last]['h'] - GAP - BOTTOM)
        over = prev_over + (over - prev_over) * ease_out(age / 0.25)
    y = TOP - over; f = font('inter_semi', FS)
    for i in sorted(shown):
        b = ctx.bubbles[i]; me = spec['messages'][i]['from'] == 'me'
        age = t - ctx.msg_start[i]; a = ease_back(age / 0.22)
        x0 = W - 40 - b['w'] if me else 40
        bw, bh = b['w'] * a, b['h'] * a
        cx = x0 + (b['w'] if me else 0)
        box = (cx - bw, y, cx, y + bh) if me else (x0, y, x0 + bw, y + bh)
        col = ui['me'] if me else ui['them']
        if spec['messages'][i].get('alert'): col = (170, 20, 30)
        d.rounded_rectangle(box, radius=30, fill=col)
        if a > 0.9:
            for k, l in enumerate(b['lines']):
                d.text((x0 + PADX, y + PADY + k * FS * 1.25), l, font=f, fill=ui['txt'])
            tm = spec['messages'][i].get('time', '')
            if tm: d.text((x0 + b['w'] - 18, y + b['h'] - 10), tm, font=font('inter_semi', 24), fill=mix(ui['txt'], col, 0.45), anchor='rb')
        y += b['h'] + GAP
    if typing_i is not None:
        d.rounded_rectangle((40, y, 200, y + 86), radius=30, fill=ui['them'])
        for k in range(3):
            bounce = math.sin(t * 9 - k * 0.9) * 8
            d.ellipse((76 + k * 36 - 11, y + 43 - 11 + bounce, 76 + k * 36 + 11, y + 43 + 11 + bounce), fill=ui['sub'])
    # header
    d.rectangle((0, 0, W, 210), fill=ui['head'])
    d.text((60, 140), '<', font=font('inter_bold', 64), fill=ui['acc'], anchor='mm')
    d.ellipse((110, 82, 210, 182), fill=mix(ui['acc'], ui['head'], 0.3))
    d.text((160, 132), spec['contact'][0].upper(), font=font('inter_bold', 54), fill=(255, 255, 255), anchor='mm')
    d.text((235, 112), spec['contact'], font=font('inter_bold', 50), fill=ui['txt'], anchor='lm')
    st = (spec.get('typing_label', 'yazıyor...') if typing_i is not None else spec.get('status', 'çevrimiçi'))
    d.text((235, 162), st, font=font('inter_semi', 34), fill=ui['acc'] if typing_i is not None else ui['sub'], anchor='lm')
    d.text((W / 2, 40), spec.get('time_label', '03:12'), font=font('inter_bold', 34), fill=ui['txt'], anchor='mm')
    # input bar
    d.rectangle((0, BOTTOM + 60, W, H), fill=ui['head'])
    d.rounded_rectangle((40, BOTTOM + 100, W - 150, BOTTOM + 190), radius=45, fill=ui['bg'])
    d.text((80, BOTTOM + 145), spec.get('input_ph', 'Mesaj'), font=font('inter_semi', 38), fill=ui['sub'], anchor='lm')
    d.ellipse((W - 130, BOTTOM + 100, W - 40, BOTTOM + 190), fill=ui['acc'])
    if glitch > 0:
        r, g, b = im.split(); sh = int(18 * glitch)
        r = ImageChops.offset(r, sh, 0); b = ImageChops.offset(b, -sh, int(sh / 3))
        im = Image.merge('RGB', (r, g, b))
        rr = random.Random(int(t * 30))
        d = ImageDraw.Draw(im)
        for _ in range(int(6 * glitch)):
            yy = rr.randint(0, H); hh = rr.randint(4, 40)
            band = im.crop((0, yy, W, yy + hh)); im.paste(band, (rr.randint(-60, 60), yy))
    return im

def draw(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec
    gf = spec.get('glitch_from')
    glitch = 0.0
    if gf is not None and gf in ctx.msg_start and t >= ctx.msg_start[gf]:
        age = t - ctx.msg_start[gf]; glitch = max(0.0, 1 - age / 0.6) + (0.25 if (int(t * 7) % 5 == 0) else 0)
    if s['kind'] == 'hook':
        im = chat_frame(ctx, ctx.tl[-1]['start'] - 0.01).filter(ImageFilter.GaussianBlur(18))
        im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.45); d = ImageDraw.Draw(im)
        a = ease_back(lt / 0.4)
        text_block(d, spec['hook'], 'anton', W / 2, 860, 940, 600, (255, 255, 255), start=120, stroke=7)
        return im
    if s['kind'] == 'end':
        im = chat_frame(ctx, t, glitch)
        im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), min(0.6, lt / 1.0 * 0.6)); d = ImageDraw.Draw(im)
        if lt > 0.3:
            text_block(d, spec['end_text'], 'anton', W / 2, 900, 940, 500, (255, 255, 255), start=120, stroke=7)
        return im
    return chat_frame(ctx, t, glitch)
