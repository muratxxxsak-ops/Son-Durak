"""Point-light figures "Just dots, until they move" (28 Dec 2026, new eye/attention format).
Only the joints of a moving figure are drawn, as identical dots on a dark board. A paused frame looks like scattered dots;
in motion the brain sees a person, a bird, a bike... (biological motion perception, Johansson 1973).
Later levels add drifting decoy dots. Reveal: the decoys fade and the body is drawn around the dots.
All figures are computed here (no motion capture, no outside material). levels_mode only.
spec: hook_big, hook_say, seed, rounds[{label, task, say, fig, noise, time}], bonus_text. Figures and answers live in FIGS."""
import math, random
from PIL import Image, ImageDraw
from engine import auto_stroke, W, H, font, mix, clamp01, text_sprite, scaled_paste, seg_at
from formats.common import bg, ring_timer, progress, level_headline, level_pop, strip_on

S, K = 960, 2                 # board size, supersampling
BX, BY = 60, 420
DOT = 15
sin, cos, pi = math.sin, math.cos, math.pi

def limb(p, a1, l1, a2, l2):
    """two-part limb from p; angles from straight down, positive = to the right"""
    q = (p[0] + l1 * sin(a1), p[1] + l1 * cos(a1)); return q, (q[0] + l2 * sin(a2), q[1] + l2 * cos(a2))

def ik(a, b, l1, l2, side=1):
    """joint between a and b"""
    dx, dy = b[0] - a[0], b[1] - a[1]; D = math.hypot(dx, dy); d = min(D, l1 + l2 - .5)
    x = (d * d + l1 * l1 - l2 * l2) / (2 * d); h = math.sqrt(max(0, l1 * l1 - x * x)) * side
    return a[0] + dx / D * x + dy / D * h, a[1] + dy / D * x - dx / D * h

# every figure returns (dots, bones): bones = (kind, points, width, tone); kind line / poly / disc / ring, tone 0 near, 1 far, 2 extra
def walker(t):
    f = 2 * pi * t * .95; bob = 9 * cos(2 * f); hip = (480, 500 + bob); sh = (492, 262 + bob); head = (506, 152 + bob)
    dots, bones = [head, sh, hip], [('line', (sh, hip), 92, 0), ('disc', (head,), 66, 0)]
    for k, ph in enumerate((0, pi)):
        th = .46 * sin(f + ph) + .04; fl = .12 + .95 * max(0, cos(f + ph)) ** 1.4
        kn, an = limb(hip, th, 165, th - fl, 165); a = -.5 * sin(f + ph); el, wr = limb(sh, a, 118, a + .45, 112)
        dots += [kn, an, el, wr]; parts = [('line', (hip, kn, an, (an[0] + 42, an[1] + 6)), 48, k), ('line', (sh, el, wr), 38, k)]
        bones = parts + bones if k else bones + parts      # far side goes behind the body
    return dots, bones

def bird(t):
    f = 2 * pi * t * 1.5; y = 480 - 34 * sin(f - .5); body = (480, y); head = (480, y - 92); tail = (480, y + 118)
    dots, bones = [head, body, tail], []
    for s in (-1, 1):
        p = (480 + s * 46, y - 10); a = .62 * sin(f); pts = [p]
        for L, lag in ((140, 0), (140, .7), (120, 1.35)):
            a = .78 * sin(f - lag) + .08; p = (p[0] + s * L * cos(a), p[1] - L * sin(a)); pts.append(p)
        dots += pts[1:]
        low = [(q[0] - s * 10, q[1] + w) for q, w in zip(pts, (96, 88, 62, 0))]
        bones.append(('poly', pts + low[::-1], 0, 1))
    bones += [('poly', [(480, y + 40), (424, y + 150), (536, y + 150)], 0, 0), ('line', ((480, y - 40), (480, y + 62)), 104, 0), ('disc', (head,), 48, 0), ('poly', [(466, y - 132), (494, y - 132), (480, y - 166)], 0, 2)]
    return dots, bones

def cyclist(t):
    f = 2 * pi * t * .85; c1, c2, cr = (250, 690), (730, 690), (470, 690); R = 158
    hip, sh, el, ha, head = (392, 392), (560, 262), (622, 366), (690, 420), (628, 176)
    dots = [head, sh, el, ha, hip]
    for c in (c1, c2): dots += [(c[0] + R * cos(f * 1.35 + q * 2 * pi / 3), c[1] + R * sin(f * 1.35 + q * 2 * pi / 3)) for q in range(3)]
    legs = []
    for k in range(2):
        pd = (cr[0] + 66 * cos(f + k * pi), cr[1] + 66 * sin(f + k * pi)); kn = ik(hip, pd, 200, 200, 1); dots += [kn, pd]; legs.append(('line', (hip, kn, pd, (pd[0] + 34, pd[1] + 4)), 44, k))
    fr = [('ring', (c,), R, 2) for c in (c1, c2)] + [('line', q, 16, 2) for q in ((c1, cr, (400, 470), c1), (cr, (668, 480), (400, 470)), ((690, 425), (668, 480), c2))]
    return dots, [legs[1]] + fr + [legs[0], ('line', (hip, sh), 84, 0), ('line', (sh, el, ha), 34, 0), ('disc', (head,), 58, 0)]

def dog(t):
    f = 2 * pi * t * 1.35; b = 8 * cos(2 * f); hip, sh = (290, 440 + b), (640, 430 + b); neck = (706, 330 + b); head = (770, 262 + b + 8 * sin(f)); nose = (872, 296 + b + 8 * sin(f))
    w = .55 * sin(2 * pi * t * 2.6); t1 = (212, 372 + b); t2 = (212 - 100 * cos(1.0 + w), 372 + b - 118 * sin(1.0 + w))
    dots, near, far = [hip, sh, head, nose, t1, t2], [], []
    for base, ph in ((sh, 0), (sh, pi), (hip, pi), (hip, 0)):
        th = .42 * sin(f + ph); fl = .1 + .9 * max(0, cos(f + ph)); kn, an = limb((base[0], base[1] + 30), th, 150, th - fl, 150); dots += [kn, an]
        (near if ph == 0 and base is sh or ph == pi and base is hip else far).append(('line', ((base[0], base[1] + 30), kn, an, (an[0] + 22, an[1] + 4)), 44, 0 if (ph == 0) == (base is sh) else 1))
    return dots, far + [('line', (hip, t1, t2), 30, 0), ('line', (hip, sh), 150, 0), ('line', (sh, neck, head), 92, 0), ('line', (head, nose), 58, 0), ('disc', (head,), 58, 0)] + near + [('line', ((head[0] - 26, head[1] - 20), (head[0] - 58, head[1] + 48)), 40, 1), ('disc', (nose,), 20, 2)]

def rope(t):
    f = 2 * pi * t * 1.45; c = cos(f); up = 62 * max(0, c) ** 1.0; bend = max(0, -c) * 26; y = -up
    head = (480, 196 + y + bend); dots, bones = [head], []; ar = []
    hipy, shy = 500 + y + bend, 306 + y + bend; wr = []
    for s in (-1, 1):
        sh, hp = (480 + s * 72, shy), (480 + s * 44, hipy); an = (480 + s * 50, 800 + y); kn = ((hp[0] + an[0]) / 2 + s * (8 + bend * 1.3), (hp[1] + an[1]) / 2)
        el = (480 + s * 138, shy + 124); w = (480 + s * 214 + 12 * sin(f), shy + 172 + 12 * c); wr.append(w)
        dots += [sh, hp, kn, an, el, w]; bones += [('line', (hp, kn, an, (an[0] + s * 24, an[1] + 8)), 48, 0), ('line', (sh, el, w), 36, 0)]
    A = 400; rp = []
    for q in range(0, 33):
        u = q / 32; rp.append((wr[0][0] + (wr[1][0] - wr[0][0]) * (1 - cos(pi * u)) / 2 - 80 * sin(pi * u) * cos(pi * u), (wr[0][1] + wr[1][1]) / 2 + A * c * sin(pi * u) ** .8))
    dots += rp[4:29:4]
    bones = ([('line', tuple(rp), 12, 2)] if sin(f) > 0 else []) + bones + [('line', ((480, shy + 24), (480, hipy)), 128, 0), ('disc', (head,), 62, 0)] + ([('line', tuple(rp), 12, 2)] if sin(f) <= 0 else [])
    return dots, bones

FIGS = {'walker': (walker, 'SOMEONE WALKING!'), 'bird': (bird, 'A FLYING BIRD!'), 'cyclist': (cyclist, 'A CYCLIST!'), 'dog': (dog, 'A HAPPY DOG!'), 'rope': (rope, 'JUMPING ROPE!')}

def build(spec):
    segs = []; n = len(spec['rounds'])
    for i, rd in enumerate(spec['rounds']):
        segs.append(dict(kind='timer', ri=i, say=spec['hook_say'] if i == 0 else rd['say'], min=float(rd['time']), pad=0))
        segs.append(dict(kind='reveal', ri=i, say=FIGS[rd['fig']][1].capitalize(), delay=0.05, min=2.6 if i == n - 1 else 1.7, pad=0.15))
    return segs

def decoys(ctx, ri, t):
    """dots that drift on their own small loops, about as fast as the joints"""
    r = random.Random(ctx.spec.get('seed', 1) * 31 + ri); out = []
    for _ in range(int(ctx.spec['rounds'][ri].get('noise', 0))):
        x, y, a, b, w, p, q = r.uniform(110, 850), r.uniform(110, 850), r.uniform(30, 80), r.uniform(30, 80), r.uniform(4, 8), r.uniform(0, 6.28), r.uniform(0, 6.28)
        out.append((x + a * sin(w * t + p), y + b * sin(w * .8 * t + q)))
    return out

def setup(ctx):
    print('dotmotion answers', [FIGS[r['fig']][1] for r in ctx.spec['rounds']], '| dots:', {r['fig']: len(FIGS[r['fig']][0](0)[0]) for r in ctx.spec['rounds']})

def sfx(ctx):
    out = [(0.0, 'boom', 0.5)]
    for s in ctx.tl:
        if s['kind'] == 'timer':
            if s['ri']: out.append((s['start'], 'whoosh', 0.7))
            for j in range(int(math.ceil(s['end'] - s['start'] - 0.01))): out.append((s['start'] + j, 'tick' if j % 2 == 0 else 'tock', 0.9))
        else: out.append((s['start'], 'ding', 0.9))
    return out

def board(ctx, ri, tt, a):
    """a: 0 = dots only, 1 = body fully drawn"""
    pal = ctx.pal; base = tuple(ctx.spec.get('board', (12, 14, 34))); im = Image.new('RGB', (S * K, S * K), base); d = ImageDraw.Draw(im)
    dots, bones = FIGS[ctx.spec['rounds'][ri]['fig']][0](tt); tones = (pal['acc'], mix(pal['acc'], (0, 0, 0), .35), pal['acc2'])
    if a > 0:
        for kind, pts, w, tone in bones:
            c = mix(base, tones[tone], a); q = [(x * K, y * K) for x, y in pts]; r = w * K / 2
            if kind == 'line':
                d.line(q, fill=c, width=int(w * K), joint='curve')
                for x, y in (q if w > 14 else ()): d.ellipse((x - r, y - r, x + r, y + r), fill=c)
            elif kind == 'poly': d.polygon(q, fill=c)
            elif kind == 'disc': x, y = q[0]; d.ellipse((x - 2 * r, y - 2 * r, x + 2 * r, y + 2 * r), fill=c)
            else: x, y = q[0]; d.ellipse((x - 2 * r, y - 2 * r, x + 2 * r, y + 2 * r), outline=c, width=18 * K)
    R = DOT * K
    for x, y in decoys(ctx, ri, tt):
        if a < 1: d.ellipse((x * K - R, y * K - R, x * K + R, y * K + R), fill=mix((255, 255, 255), base, a))
    for x, y in dots:
        if a > 0: d.ellipse((x * K - R - 8, y * K - R - 8, x * K + R + 8, y * K + R + 8), fill=mix(base, (20, 20, 40), a))
        d.ellipse((x * K - R, y * K - R, x * K + R, y * K + R), fill=(255, 255, 255))
    return im.reduce(K)

def draw(ctx, t):
    s, lt = seg_at(ctx, t); spec = ctx.spec; pal = ctx.pal; ri = s['ri']; rd = spec['rounds'][ri]; rev = s['kind'] == 'reveal'
    im = bg(ctx, t, spec.get('bg_style', 'rays')); d = ImageDraw.Draw(im)
    lv0 = next(x['start'] for x in ctx.tl if x.get('ri') == ri)
    d.rounded_rectangle((BX - 12, BY - 12, BX + S + 12, BY + S + 12), radius=20, fill=(20, 160, 75) if rev else (255, 255, 255))
    im.paste(board(ctx, ri, t - lv0 + .12, clamp01(lt / .25) if rev else 0), (BX, BY))
    progress(d, ctx, ri, len(spec['rounds']), y=150, w=520)
    d.text((W / 2 + 10, 222), f"{rd['label']} · {rd['task']}", font=font('anton', 60), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    txt, z = (FIGS[rd['fig']][1], 1 + .18 * math.exp(-lt * 7)) if rev else (level_headline(spec, ri, 'WHAT IS IT?'), level_pop(spec, lt))
    sp = text_sprite(txt, 'anton', 100, pal['acc'], 12, auto_stroke(pal['acc'])); scaled_paste(im, sp, W / 2, 335, z, maxw=800); d = ImageDraw.Draw(im)
    cy = BY + S + 105
    if not rev:
        T = s['end'] - s['start']; rem = T - lt
        d.ellipse((W / 2 - 88, cy - 88, W / 2 + 88, cy + 88), fill=mix(pal['bg1'], (0, 0, 0), 0.35))
        ring_timer(d, W / 2, cy, 74, rem / T, pal['acc'] if rem > 1.2 else (255, 60, 60), mix(pal['bg1'], (0, 0, 0), 0.1), 16, int(math.ceil(rem)))
        if not strip_on(ctx, t): d.text((W / 2, 1700), 'Pause it: just dots!', font=font('archivo', 52), fill=pal['fg'], anchor='mm', stroke_width=5, stroke_fill=auto_stroke(pal['fg']))
    else: d.text((W / 2, cy), 'DID YOU SEE IT?', font=font('anton', 84), fill=pal['fg'], anchor='mm', stroke_width=6, stroke_fill=auto_stroke(pal['fg']))
    return im
