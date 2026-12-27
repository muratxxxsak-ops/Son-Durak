"""Follow the ball / shell game (18 Dec 2026, new eye/attention format).
A ball is shown under one cup, the cups shuffle (faster every round; 'double' rounds swap two pairs at once),
then the viewer gets a countdown to pick a cup. Reveal: empty cups lift one by one (pop), then the ball cup (ding + crunch).
The answer is NOT hand-picked: it comes from simulating the seeded swap list (same list drives the animation).
spec: hook_big, hook, hook_say, ball_name, rounds[{label, task, say, cups, swaps, swap_dur, double?, time?}],
      outro_big, outro, outro_say, seed, cup_color?, ball_color?
levels_mode (23 Dec 2026): no hook/outro screens; every level = short 'intro' (prize visible) -> shuffle -> timer -> reveal.
skin: 'xmas' draws Santa hats and a gift, 'party' (27 Dec 2026) party hats and cookies; cup_word / prize_word change the texts.
round 'prizes': 2 (27 Dec 2026, levels_mode) hides two prizes, the viewer has to track both."""
import math, os, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, ease_out, ease_in_out, ease_back, text_block, text_sprite, scaled_paste, caption
from formats.common import bg, ring_timer, progress, shake, level_headline, level_pop
from formats import xmas, newyear

WORDS = ['one', 'two', 'three', 'four', 'five']
BASE_Y = 1170          # y of the cups' rim (table line)
INK = (25, 25, 35)

# ------------------------------------------------------------------ simulation (shared by build + setup)
def slots_x(n):
    if n == 3: return [250, 540, 830], 1.2
    if n == 5: return [140, 340, 540, 740, 940], 0.80
    return [180, 420, 660, 900], 0.95

def plan_round(rd, seed, ri, prev_answer):
    n = rd['cups']; r = random.Random(seed * 100 + ri * 7 + 3)
    for _ in range(4000):
        start = r.randrange(n); ball = start; moves = []
        for k in range(rd['swaps']):
            if rd.get('double') and n >= 4 and k % 2 == 1:
                perm = list(range(n)); r.shuffle(perm)
                pairs = [tuple(sorted(perm[0:2])), tuple(sorted(perm[2:4]))]
            else:
                if r.random() < 0.7:
                    a = ball; b = r.choice([s for s in range(n) if s != a])
                else:
                    a, b = r.sample(range(n), 2)
                pairs = [tuple(sorted((a, b)))]
            if moves and pairs == moves[-1]: continue   # no identical back-to-back swap (it would just undo)
            moves.append(pairs)
            for a, b in pairs:
                if ball == a: ball = b
                elif ball == b: ball = a
        if len(moves) != rd['swaps']: continue
        if ri > 0 and ball == start: continue
        if ball == prev_answer: continue
        # ball must move in at least 60% of swaps so it's a real tracking test
        b2 = start; moved = 0
        for m in moves:
            for a, b in m:
                if b2 in (a, b): moved += 1; b2 = b if b2 == a else a; break
        if moved < 0.6 * len(moves): continue
        if rd.get('prizes', 1) == 2:
            s2 = r.choice([s for s in range(n) if s != start]); b2 = s2; moved = 0
            for m in moves:
                for a, b in m:
                    if b2 in (a, b): moved += 1; b2 = b if b2 == a else a; break
            if b2 == s2 or moved < 0.4 * len(moves): continue
            return dict(start=start, moves=moves, answer=ball, start2=s2, answer2=b2)
        return dict(start=start, moves=moves, answer=ball)
    raise RuntimeError('no valid shuffle')

def plans(spec):
    out = []; prev = None
    for ri, rd in enumerate(spec['rounds']):
        p = plan_round(rd, spec.get('seed', 1), ri, prev); out.append(p); prev = p['answer']
    return out

STAGGER = 0.42
def reveal_offsets(n):
    """seconds into the reveal seg: empty cups lift one by one, then the ball cup."""
    if STAGGER != 0.42: return [0.05 + STAGGER * k for k in range(n - 1)], 0.05 + STAGGER * (n - 1) + 0.1
    return [0.25 + 0.42 * k for k in range(n - 1)], 0.25 + 0.42 * (n - 1) + 0.15

def answers(p):
    return sorted([p['answer']] + ([p['answer2']] if 'answer2' in p else []))

def shells(rd):
    """reveal steps of a round: one per empty cup, then all prizes together."""
    return rd['cups'] - rd.get('prizes', 1) + 1

def build(spec):
    global STAGGER
    P = plans(spec); STAGGER = 0.16 if spec.get('levels_mode') else 0.42
    if spec.get('levels_mode'):
        print('shell answers', [[a + 1 for a in answers(p)] for p in P], 'starts', [sorted(p[k] + 1 for k in ('start', 'start2') if k in p) for p in P])
        segs = []; nr = len(P); word = spec.get('cup_word', 'cup').capitalize()
        for i, rd in enumerate(spec['rounds']):
            segs.append(dict(kind='intro', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd.get('show', 1.0)), pad=-9))
            segs.append(dict(kind='shuffle', ri=i, min=rd['swaps'] * rd['swap_dur'] + 0.15, pad=0))
            segs.append(dict(kind='timer', ri=i, min=float(rd.get('time', 2.0)), pad=0))
            _, tc = reveal_offsets(shells(rd)); al = answers(P[i])
            segs.append(dict(kind='reveal', ri=i, say=f"{word}{'s' if len(al) > 1 else ''} {' and '.join(WORDS[a] for a in al)}!", delay=tc, min=tc + (1.9 if i == nr - 1 else 0.95), pad=0.1))
        return segs
    segs = [dict(kind='hook', say=spec['hook_say'], min=2.6, pad=0.25)]
    for i, rd in enumerate(spec['rounds']):
        n = rd['cups']; shuffle_t = rd['swaps'] * rd['swap_dur'] + 0.25
        segs.append(dict(kind='intro', ri=i, say=rd['say'], min=1.5, pad=0.1))
        segs.append(dict(kind='shuffle', ri=i, min=shuffle_t, pad=0))
        segs.append(dict(kind='timer', ri=i, min=float(rd.get('time', 2.5)), pad=0))
        _, tc = reveal_offsets(n)
        segs.append(dict(kind='reveal', ri=i, say=f"Cup {WORDS[P[i]['answer']]}!", delay=tc, min=tc + 1.25, pad=0.35))
    segs.append(dict(kind='outro', say=spec['outro_say'], min=2.8, pad=0.7))
    return segs

# ------------------------------------------------------------------ drawing
def draw_hat(im, x, yb, s, lift=0.0):
    w, h = 236 * s, 285 * s; sp = xmas.hat(w, h); im.paste(sp, (int(x - w / 2), int(yb - lift - h + 8)), sp)

def draw_gift(im, x, yb, s):
    k = 158 * s; sp = xmas.sprite('gift', False, k); im.paste(sp, (int(x - k / 2), int(yb - k * 0.94)), sp)

def draw_partyhat(im, x, yb, s, lift=0.0):
    k = 292 * s; sp = newyear.sprite('partyhat', False, k); im.paste(sp, (int(x - k / 2), int(yb - lift - k * 0.94)), sp)

def draw_cookie(im, x, yb, s):
    k = 136 * s; key = int(k)
    if key not in _cookie:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'emoji', 'cookie.png')
        _cookie[key] = Image.open(p).convert('RGBA').resize((key, key), Image.LANCZOS)
    im.paste(_cookie[key], (int(x - k / 2), int(yb - k)), _cookie[key])
_cookie = {}

def draw_cup(d, x, yb, s, col, lift=0.0, label=None):
    bw, tw, h = 220 * s, 140 * s, 240 * s
    y = yb - lift
    dark = mix(col, (0, 0, 0), 0.28); light = mix(col, (255, 255, 255), 0.45)
    d.polygon([(x - bw / 2, y), (x + bw / 2, y), (x + tw / 2, y - h), (x - tw / 2, y - h)], fill=col, outline=INK, width=max(3, int(6 * s)))
    # glossy stripe + bands
    d.polygon([(x - bw * 0.34, y - 30 * s), (x - bw * 0.2, y - 30 * s), (x - tw * 0.12, y - h + 18 * s), (x - tw * 0.26, y - h + 18 * s)], fill=light)
    d.rectangle((x - bw * 0.43, y - 118 * s, x + bw * 0.43, y - 100 * s), fill=dark)
    d.ellipse((x - tw / 2, y - h - 18 * s, x + tw / 2, y - h + 18 * s), fill=dark, outline=INK, width=max(3, int(6 * s)))
    d.rounded_rectangle((x - bw / 2 - 10 * s, y - 28 * s, x + bw / 2 + 10 * s, y + 4 * s), radius=int(14 * s), fill=dark, outline=INK, width=max(3, int(5 * s)))

def draw_ball(d, x, yb, s, col):
    r = 52 * s; cy = yb - r - 4
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=col, outline=INK, width=max(3, int(5 * s)))
    d.ellipse((x - r * 0.55, cy - r * 0.6, x - r * 0.1, cy - r * 0.2), fill=mix(col, (255, 255, 255), 0.7))

def shadow(d, x, yb, s, k=1.0, base=(0, 0, 0)):
    w = 130 * s * k
    d.ellipse((x - w, yb - 14 * s, x + w, yb + 22 * s), fill=mix(base, (0, 0, 0), 0.35))

def setup(ctx):
    ctx.P = plans(ctx.spec)
    ctx.cup_col = tuple(ctx.spec.get('cup_color', ctx.pal['acc']))
    ctx.ball_col = tuple(ctx.spec.get('ball_color', ctx.pal['acc2']))

def cup_state(ctx, ri, s, lt):
    """returns list of (x, y_offset, scale_mul, z) per cup, cup_of_ball index and slot list."""
    rd = ctx.spec['rounds'][ri]; p = ctx.P[ri]; n = rd['cups']
    xs, sc = slots_x(n)
    slot_of = list(range(n))           # cup c sits at slot slot_of[c]; cups are identical so cup id == start slot
    ball_cup = p['start']
    moves = p['moves']
    if s['kind'] == 'shuffle':
        k_done = min(len(moves), int(lt / rd['swap_dur'])); frac = (lt - k_done * rd['swap_dur']) / rd['swap_dur']
    elif s['kind'] in ('intro', 'hook'):
        k_done, frac = 0, 0.0
    else:
        k_done, frac = len(moves), 0.0
    for m in moves[:k_done]:
        inv = {v: c for c, v in enumerate(slot_of)}
        for a, b in m:
            ca, cb = inv[a], inv[b]; slot_of[ca], slot_of[cb] = b, a
    out = []
    active = {}
    if k_done < len(moves) and s['kind'] == 'shuffle':
        inv = {v: c for c, v in enumerate(slot_of)}
        for j, (a, b) in enumerate(moves[k_done]):
            active[inv[a]] = (a, b, 1, j); active[inv[b]] = (b, a, -1, j)
    e = ease_in_out(clamp01(frac))
    for c in range(n):
        if c in active:
            a, b, side, j = active[c]
            x = xs[a] + (xs[b] - xs[a]) * e
            arc = math.sin(math.pi * e) * (70 if j == 0 else 50)
            out.append((x, -arc * side, 1 - 0.07 * side * math.sin(math.pi * e), -side))
        else:
            out.append((xs[slot_of[c]], 0.0, 1.0, 0))
    return out, ball_cup, slot_of, sc

def prize_cups(ctx, ri):
    p = ctx.P[ri]; return [p[k] for k in ('start', 'start2') if k in p]      # cup id == start slot

def lift_amount(ctx, ri, s, lt, c, ball_cup, slot_of):
    rd = ctx.spec['rounds'][ri]; n = rd['cups']
    if s['kind'] == 'hook':
        return 190 if c == ball_cup else 0
    if s['kind'] == 'intro':
        if c not in prize_cups(ctx, ri): return 0
        T = s['end'] - s['start']
        if ri == 0 or ctx.spec.get('levels_mode'): return 190 * (1 - ease_in_out(clamp01((lt - (T - 0.45)) / 0.4)))
        up = ease_out(clamp01(lt / 0.3)); down = ease_in_out(clamp01((lt - (T - 0.45)) / 0.4))
        return 190 * up * (1 - down)
    if s['kind'] == 'reveal':
        offs, tc = reveal_offsets(shells(rd)); prizes = prize_cups(ctx, ri)
        empties = [cc for cc in sorted(range(n), key=lambda q: slot_of[q]) if cc not in prizes]
        if c in prizes: t0 = tc; hgt = 210
        else: t0 = offs[empties.index(c)]; hgt = 150
        return hgt * ease_back(clamp01((lt - t0) / 0.3))
    return 0

def sfx(ctx):
    out = []
    for s in ctx.tl:
        k = s['kind']
        if k == 'hook': out.append((s['start'], 'boom', 0.6))
        if k == 'intro': out.append((s['start'], 'whoosh', 0.6))
        if k == 'shuffle':
            rd = ctx.spec['rounds'][s['ri']]
            for j in range(rd['swaps']): out.append((s['start'] + j * rd['swap_dur'], 'swoosh_up', 0.8))
        if k == 'timer':
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        if k == 'reveal':
            offs, tc = reveal_offsets(shells(ctx.spec['rounds'][s['ri']]))
            for o in offs: out.append((s['start'] + o, 'pop', 0.8))
            out.append((s['start'] + tc, 'ding', 0.9))
        if k == 'outro': out.append((s['start'], 'reveal', 0.7))
    return out

def table(ctx, im, d):
    pal = ctx.pal
    d.rounded_rectangle((40, BASE_Y - 40, W - 40, BASE_Y + 250), radius=40, fill=mix(pal['bg1'], (0, 0, 0), 0.12))

def scene(ctx, im, ri, s, lt, labels=False, highlight=None):
    d = ImageDraw.Draw(im); table(ctx, im, d)
    st, ball_cup, slot_of, sc = cup_state(ctx, ri, s, lt)
    n = len(st)
    bx, by_off, bs, _ = st[ball_cup]
    shade = mix(ctx.pal['bg1'], (0, 0, 0), 0.12)
    for c in range(n): shadow(d, st[c][0], BASE_Y + st[c][1] * 0.3, sc * st[c][2], base=shade)
    skin = ctx.spec.get('skin'); hat = dict(xmas=draw_hat, party=draw_partyhat).get(skin); prize = dict(xmas=draw_gift, party=draw_cookie).get(skin)
    if not skin: draw_ball(d, bx, BASE_Y + by_off * 0.3, sc * bs, ctx.ball_col)
    elif s['kind'] != 'shuffle':
        for c in prize_cups(ctx, ri):
            if skin == 'party' and lift_amount(ctx, ri, s, lt, c, ball_cup, slot_of) <= 1: continue      # a cone is narrower than the cookie: never let it peek out
            prize(im, st[c][0], BASE_Y + st[c][1] * 0.3, sc * st[c][2])
    for c in sorted(range(n), key=lambda q: st[q][3]):
        x, yo, sm, _ = st[c]
        lf = lift_amount(ctx, ri, s, lt, c, ball_cup, slot_of)
        if skin: hat(im, x, BASE_Y + yo * 0.3, sc * sm, lf)
        else: draw_cup(d, x, BASE_Y + yo * 0.3, sc * sm, ctx.cup_col, lift=lf)
    if labels:
        xs, _ = slots_x(n)
        for k, x in enumerate(xs):
            hl = highlight is not None and k in (highlight if isinstance(highlight, list) else [highlight])
            R = 50 if not hl else 58
            fill = (255, 214, 10) if hl else (255, 255, 255)
            d.ellipse((x - R, BASE_Y + 140 - R, x + R, BASE_Y + 140 + R), fill=fill, outline=INK, width=6)
            d.text((x, BASE_Y + 142), str(k + 1), font=font('anton', 64 if not hl else 74), fill=INK, anchor='mm')
    return d

def headline(ctx, im, text, y, a=1.0, size=120, col=None):
    col = col or ctx.pal['acc']
    sp = text_sprite(text, 'anton', size, col, 12, auto_stroke(col)); scaled_paste(im, sp, W / 2, y, a, maxw=980)

def draw_levels(ctx, t):
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]
    im = bg(ctx, t, spec.get('bg_style', 'dots')); d = ImageDraw.Draw(im); word = spec.get('cup_word', 'cup').upper()
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    k = s['kind']; _, tc = reveal_offsets(shells(rd)); ans = answers(ctx.P[ri]); two = len(ans) > 1; shown = k == 'reveal' and lt >= tc
    scene(ctx, im, ri, s, lt, labels=k in ('timer', 'reveal'), highlight=ans if shown else None)
    if k == 'intro': headline(ctx, im, level_headline(spec, ri, f"WATCH {'BOTH' if two else 'THE'} {spec.get('prize_word', 'ball').upper()}{'S' if two else ''}"), 430, level_pop(spec, lt), 120)
    elif k == 'shuffle': headline(ctx, im, "DON'T BLINK", 430 + shake(t, 3)[1], 1.0, 120, col=pal['fg'])
    elif shown: headline(ctx, im, f"{word}{'S' if two else ''} {' + '.join(str(a + 1) for a in ans)}!", 430, 1.0 + 0.18 * math.exp(-(lt - tc) * 7), 150)
    else: headline(ctx, im, f"WHICH {'2 ' + word + 'S' if two else word}?", 430, 1.0, 130)
    if k == 'timer':
        d = ImageDraw.Draw(im); T = s['end'] - s['start']; rem = T - lt; ox, oy = shake(t, 5 if rem < 1.0 else 0)
        ring_timer(d, W / 2 + ox, 1570 + oy, 88, rem / T, pal['acc'] if rem > 1.0 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.25), 17, int(math.ceil(rem)), fill=pal['fg'])
    return im

def draw(ctx, t):
    if ctx.spec.get('levels_mode'): return draw_levels(ctx, t)
    from engine import seg_at
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal
    im = bg(ctx, t, spec.get('bg_style', 'dots'))
    if s['kind'] == 'hook':
        a = 0.9 + 0.1 * ease_back(lt / 0.45)
        scene(ctx, im, 0, s, lt)
        headline(ctx, im, spec.get('hook_big', 'FOLLOW THE BALL'), 330, a, 150)
        d = ImageDraw.Draw(im)
        text_block(d, spec['hook'], 'archivo', W / 2, 1560, 940, 240, pal['fg'], start=72, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        caption(ctx, im, t, cy=1780, size=60, fill=pal['fg'], hi=pal['acc'])
        return im
    if s['kind'] == 'outro':
        d = ImageDraw.Draw(im); a = ease_back(lt / 0.45)
        sp = text_sprite(spec.get('outro_big', '?/3'), 'anton', 280, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 680, a)
        text_block(d, spec['outro'], 'archivo', W / 2, 1110, 920, 400, pal['fg'], start=88, stroke=6, stroke_fill=auto_stroke(pal['fg']))
        return im
    ri = s['ri']; rd = spec['rounds'][ri]; nr = len(spec['rounds'])
    d = ImageDraw.Draw(im)
    progress(d, ctx, ri, nr, y=150, w=520)
    d.text((W / 2 + 40, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 64), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    ball = spec.get('ball_name', 'BALL')
    if s['kind'] == 'intro':
        scene(ctx, im, ri, s, lt)
        headline(ctx, im, f'WATCH THE {ball}', 430, ease_back(clamp01(lt / 0.4)), 110)
        caption(ctx, im, t, cy=1760, size=66, fill=pal['fg'], hi=pal['acc'])
    elif s['kind'] == 'shuffle':
        scene(ctx, im, ri, s, lt)
        ox, oy = shake(t, 3)
        headline(ctx, im, "DON'T BLINK", 430 + oy, 1.0, 110, col=pal['fg'])
        k = min(rd['swaps'], int(lt / rd['swap_dur']) + 1)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1560), f'SWAP {k}/{rd["swaps"]}', font=font('anton', 70), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    elif s['kind'] == 'timer':
        scene(ctx, im, ri, s, lt, labels=True)
        headline(ctx, im, 'WHICH CUP?', 430, 0.9 + 0.1 * ease_back(clamp01(lt / 0.35)), 130)
        d = ImageDraw.Draw(im)
        T = s['end'] - s['start']; rem = T - lt; ox, oy = shake(t, 5 if rem < 1.2 else 0)
        ring_timer(d, W / 2 + ox, 1600 + oy, 100, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.25), 18, int(math.ceil(rem)), fill=pal['fg'])
    else:  # reveal
        n = rd['cups']; _, tc = reveal_offsets(n); ans = ctx.P[ri]['answer']
        scene(ctx, im, ri, s, lt, labels=True, highlight=ans if lt >= tc else None)
        if lt >= tc:
            pop = 1.0 + 0.18 * math.exp(-(lt - tc) * 7)
            headline(ctx, im, f'CUP {ans + 1}!', 430, pop, 150)
        else:
            headline(ctx, im, 'WHICH CUP?', 430, 1.0, 130)
        caption(ctx, im, t, cy=1620, size=70, fill=pal['fg'], hi=pal['acc'])
    return im
