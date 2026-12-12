"""Long-form video: 32-COLOR BALL WORLD CUP (1280x720, 30 fps, ~25 min). Built on long_tournament.py.
Usage: python3 long_worldcup.py specs/L002.json [--still] [--jobs 2]
32 colors -> 8 groups of 4 (Sumo Ring, last two go through)
         -> round of 16 (Ring Escape: first ball OUT advances)
         -> quarterfinals (Stay Inside: first ball OUT is eliminated)
         -> semifinals, best of 3 (sumo / escape / inside, rotating)
         -> 3rd place (sumo) -> final, best of 5.
Every result comes from the physics simulation; the narration is written after the simulations.
"""
import sys, os, json, math, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import long_tournament as L
from long_tournament import W, H, AX, ball, glow, subtitle, mascot, line_at, bgimg
from engine import font, mix, ease_out, text_sprite, scaled_paste

GAMES = {'sumo': ('Sumo Ring', 'last ball on the ring wins', 'The sumo ring. Push your rival off the edge.'),
         'escape': ('Ring Escape', 'first ball OUT wins', 'Ring escape. The first ball out of the ring wins.'),
         'inside': ('Stay Inside', 'first ball OUT loses', 'Stay inside. The first ball that slips out loses.')}
BRAND = ['COLOR BALL WORLD CUP']

def header(d, stage, sub=None):
    d.rounded_rectangle((20, 18, 400, 64), radius=22, fill=(0, 0, 0))
    d.text((210, 41), BRAND[0], font=font('archivo', 20), fill=(255, 214, 10), anchor='mm')
    d.text((210, 108), stage, font=font('anton', 40 if len(stage) > 18 else 44), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    if sub: d.text((210, 152), sub, font=font('archivo', 15), fill=(200, 200, 230), anchor='mm')
L.header = header

def frame_title(seg, t, B):
    im = bgimg('intro'); d = ImageDraw.Draw(im); n = len(B['names'])
    for i in range(n):
        ring = i % 2; ang = 2 * math.pi * (i // 2) / (n // 2) + t * (0.3 if ring else -0.22)
        rx, ry = (560, 290) if ring else (470, 230)
        ball(d, None, W / 2 + math.cos(ang) * rx, H / 2 + 20 + math.sin(ang) * ry, 20, B['cols'][i])
    a = ease_out(t / 1.2)
    sp = text_sprite('BALL WORLD CUP', 'anton', 110, (255, 255, 255), 8, (0, 0, 0)); scaled_paste(im, sp, W / 2, H / 2 - 50, 0.6 + 0.4 * a, maxw=1000)
    sp = text_sprite('32 COLORS · 8 GROUPS · 1 CHAMPION', 'archivo', 40, (255, 214, 10), 5, (0, 0, 0)); scaled_paste(im, sp, W / 2, H / 2 + 45, a, maxw=900)
    if t > 3: d.text((W / 2, H / 2 + 105), 'Pick your color and comment it NOW', font=font('archivo', 30), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_groups(seg, t, B):
    im = bgimg('intro'); d = ImageDraw.Draw(im)
    d.text((W / 2, 46), seg['title'], font=font('anton', 52), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    for g in range(8):
        x0 = 30 + (g % 4) * 308; y0 = 90 + (g // 4) * 220
        d.rounded_rectangle((x0, y0, x0 + 290, y0 + 200), radius=18, fill=(0, 0, 0))
        d.text((x0 + 145, y0 + 22), f'GROUP {"ABCDEFGH"[g]}', font=font('archivo', 22), fill=(255, 214, 10), anchor='mm')
        for k, i in enumerate(B['groups'][g]):
            y = y0 + 60 + k * 36; q = B['qual'].get(i) if seg['done'] else None; out = seg['done'] and q is None
            d.ellipse((x0 + 20, y - 12, x0 + 44, y + 12), fill=mix(B['cols'][i], (50, 50, 50), 0.7) if out else B['cols'][i], outline=(255, 255, 255), width=2)
            d.text((x0 + 56, y), B['names'][i].upper(), font=font('archivo', 22), fill=(120, 120, 130) if out else (255, 255, 255), anchor='lm')
            if seg['done']: d.text((x0 + 276, y), 'IN' if q else 'OUT', font=font('archivo', 18), fill=(60, 230, 120) if q else (255, 90, 90), anchor='rm')
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_pairs(seg, t, B):
    im = bgimg('intro'); d = ImageDraw.Draw(im)
    d.text((W / 2, 50), seg['title'], font=font('anton', 54), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((W / 2, 100), seg['rule'], font=font('archivo', 22), fill=(255, 214, 10), anchor='mm')
    pairs = seg['pairs']; n = len(pairs); cols = 2 if n > 4 else 1
    rows = math.ceil(n / cols); cw = 560; x_start = W / 2 - cw * cols / 2
    for k, (a, b) in enumerate(pairs):
        cx = x_start + (k // rows) * cw + cw / 2; cy = 160 + (k % rows) * min(90, 420 / max(1, rows - 1) if rows > 1 else 90) + (0 if rows > 1 else 120)
        d.rounded_rectangle((cx - 260, cy - 30, cx + 260, cy + 30), radius=30, fill=(0, 0, 0))
        for side, i in ((-1, a), (1, b)):
            bx = cx - 236 if side < 0 else cx + 236
            d.ellipse((bx - 14, cy - 14, bx + 14, cy + 14), fill=B['cols'][i], outline=(255, 255, 255), width=2)
            d.text((cx - 212 if side < 0 else cx + 212, cy), B['names'][i].upper(), font=font('archivo', 22), fill=(255, 255, 255), anchor='lm' if side < 0 else 'rm')
        d.text((cx, cy), 'VS', font=font('anton', 30), fill=(255, 90, 90), anchor='mm')
    subtitle(im, line_at(seg, t)); mascot(im, t)
    return im

def frame_champion(seg, t, B):
    im = L.frame_champion(seg, t, B)
    return im

_base_frame = L.frame
def frame(seg, t, B):
    k = seg['type']
    if k == 'title': return frame_title(seg, t, B)
    if k == 'groups': return frame_groups(seg, t, B)
    if k == 'pairs': return frame_pairs(seg, t, B)
    return _base_frame(seg, t, B)
L.frame = frame

def andlist(xs): return ', '.join(xs[:-1]) + ' and ' + xs[-1]

def build(spec):
    rnd = random.Random(spec['seed'])
    names = [b['name'] for b in spec['balls']]; cols = [tuple(b['color']) for b in spec['balls']]; N = lambda i: names[i]
    order = list(range(32)); rnd.shuffle(order); groups = [order[g * 4:(g + 1) * 4] for g in range(8)]
    B = dict(names=names, cols=cols, groups=groups, qual={}, state=dict(qual={}, qf_pairs=[], qf_win=[], sf_win=[]))
    segs = []; seed = spec['seed'] * 10
    segs.append(dict(type='title', voice=[spec['intro_say']], min=9))
    segs.append(dict(type='groups', done=False, title='THE DRAW', voice=[spec['draw_say']], min=10))
    first, second = [], []
    for g in range(8):
        idx = groups[g]; m = L.run_sumo(4, seed + g * 97, need_two=True)
        outs = [e[2] for e in m['sim']['events'] if e[1] == 'out'][:2]; surv = [k for k in range(4) if k not in outs]
        first.append(idx[surv[0]]); second.append(idx[surv[1]])
        for k in surv: B['qual'][idx[k]] = "ABCDEFGH"[g]
        L_ = "ABCDEFGH"[g]
        intro = f"Group {L_}. {andlist([N(i) for i in idx])}. " + spec['group_lines'][g]
        res = [f"{N(idx[surv[0]])} and {N(idx[surv[1]])} go through! {N(idx[outs[0]])} and {N(idx[outs[1]])} are out."]
        if g == 3: res.append(spec['mid_cta'])
        segs.append(dict(type='match', m=m, idx=idx, pal='groups', stage=f'GROUP {L_}', rule='Sumo Ring · last 2 on the ring go through',
                         voice=[intro], result=res, result_big='TWO GO THROUGH!', result_col=(60, 230, 120)))
    segs.append(dict(type='groups', done=True, title='GROUP STAGE: RESULTS', voice=[spec['groups_done_say']], min=8))
    r16 = []
    for g in range(0, 8, 2):
        r16 += [(first[g], second[g + 1]), (first[g + 1], second[g])]
    def ko(stage_name, pairs, mode, pal, base, intro_line):
        segs.append(dict(type='pairs', title=stage_name.upper(), rule=f"{GAMES[mode][0]} · {GAMES[mode][1]}", pairs=pairs,
                         voice=[intro_line + ' ' + '. '.join(f"{N(a)} against {N(b)}" for a, b in pairs) + '.'], min=8))
        wins = []
        for q, (a, b) in enumerate(pairs):
            m = L.run_ring(2, base + q * 53, mode); idx = [a, b]; w = idx[m['winner']]; l = idx[1 - m['winner']]; wins.append(w)
            say = f"{stage_name} {q + 1}. {N(a)} against {N(b)}."
            res = f"{N(w)} escapes first and goes through!" if mode == 'escape' else f"{N(l)} slips out! {N(w)} goes through!"
            segs.append(dict(type='match', m=m, idx=idx, pal=pal, stage=f'{stage_name.upper()} {q + 1}', rule=f"{GAMES[mode][0]} · {GAMES[mode][1]}",
                             single=True, voice=[say], result=[res], result_big=f'{N(w).upper()} GOES THROUGH', result_col=B['cols'][w]))
        return wins
    w16 = ko('Round of 16', r16, 'escape', 'qf', seed + 1000, spec['r16_say'])
    qf = [(w16[2 * k], w16[2 * k + 1]) for k in range(4)]
    w8 = ko('Quarterfinal', qf, 'inside', 'sf', seed + 1500, spec['qf_say'])
    sfp = [(w8[0], w8[1]), (w8[2], w8[3])]
    def series(stage, a, b, best, pal, base, start_game=0):
        need = best // 2 + 1; wins = [0, 0]; idx = [a, b]; r_i = 0; kinds = ['sumo', 'escape', 'inside']
        while max(wins) < need:
            kind = kinds[(start_game + r_i) % 3]
            m = L.run_sumo(2, base + r_i * 31) if kind == 'sumo' else L.run_ring(2, base + r_i * 31, kind)
            w = m['winner']; wins[w] += 1
            done = max(wins) == need
            res = [f"{N(idx[w])} wins {stage.lower()}!" if done else f"{N(idx[w])} takes round {r_i + 1}. {N(a)} {wins[0]}, {N(b)} {wins[1]}."]
            segs.append(dict(type='match', m=m, idx=idx, pal=pal, stage=f'{stage.upper()} · R{r_i + 1}', rule=f"{GAMES[kind][0]} · {GAMES[kind][1]} · best of {best}",
                             single=True, voice=[f"{stage}, round {r_i + 1}. " + GAMES[kind][2]], result=res,
                             result_big=f'{N(idx[w]).upper()} TAKES ROUND {r_i + 1}', result_col=B['cols'][idx[w]],
                             after_score=f"{N(a)} {wins[0]} – {wins[1]} {N(b)}"))
            r_i += 1
        return idx[0] if wins[0] == need else idx[1], idx[1] if wins[0] == need else idx[0]
    segs.append(dict(type='pairs', title='SEMIFINALS', rule='Best of 3 · all three games', pairs=sfp,
                     voice=[spec['sf_say'].format(A=N(sfp[0][0]), B=N(sfp[0][1]), C=N(sfp[1][0]), D=N(sfp[1][1]))], min=8))
    f1, l1 = series('Semifinal 1', *sfp[0], 3, 'sf', seed + 2000, 0)
    f2, l2 = series('Semifinal 2', *sfp[1], 3, 'sf', seed + 2200, 1)
    m = L.run_sumo(2, seed + 2500); idx = [l1, l2]; w3 = idx[m['winner']]
    segs.append(dict(type='match', m=m, idx=idx, pal='qf', stage='3RD PLACE', rule='Sumo Ring · last ball on the ring takes bronze', single=True,
                     voice=[f"The match for third place. {N(l1)} against {N(l2)} on the sumo ring."],
                     result=[f"{N(w3)} takes the bronze!"], result_big=f'{N(w3).upper()} TAKES BRONZE', result_col=B['cols'][w3]))
    segs.append(dict(type='pairs', title='THE FINAL', rule='Best of 5 · first to 3 round wins', pairs=[(f1, f2)],
                     voice=[spec['final_say'].format(A=N(f1), B=N(f2))], min=8))
    champ, runner = series('The final', f1, f2, 5, 'final', seed + 3000, 2)
    B.update(champ=champ, runner=runner, third=w3, sf_lose=[l1, l2])
    segs.append(dict(type='champion', voice=[spec['champ_say'].format(C=N(champ), R=N(runner), T=N(w3))], min=12))
    return B, segs

def main():
    a = sys.argv[1:]; spec = json.load(open(a[0])); jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 2
    B, segs = build(spec); total = L.timeline(spec, B, segs)
    print(f"{spec['id']} segments={len(segs)} total={total / 60:.1f} min champion={B['names'][B['champ']]}", flush=True)
    L._G.update(spec=spec, B=B, segs=segs)
    if '--still' in a:
        picks = []
        for s in segs:
            if s['type'] != 'match': picks.append(frame(s, s['dur'] * 0.5, B))
            else: picks.append(frame(s, s['sim_start'] + s['m']['stop'] + 1.0, B))
        picks = picks[:40]; cn = 5; rows = math.ceil(len(picks) / cn); sheet = Image.new('RGB', (320 * cn, 180 * rows))
        for i, im in enumerate(picks): sheet.paste(im.resize((320, 180)), ((i % cn) * 320, (i // cn) * 180))
        sheet.save(f"/tmp/cs/{spec['id']}.jpg", quality=85); print('still', f"/tmp/cs/{spec['id']}.jpg"); return
    outdir = f"/tmp/long_{spec['id']}"; os.makedirs(outdir, exist_ok=True)
    with Pool(jobs) as pool: files = pool.map(L.render_seg, [(i, outdir) for i in range(len(segs))])
    lst = f'{outdir}/list.txt'; open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    dst = os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}.mp4")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', dst], check=True)
    t = 0.0; chapters = []; seen = set()
    for s in segs:
        if s['type'] == 'title': lab = 'Pick your color'
        elif s['type'] == 'champion': lab = 'The champion'
        elif s['type'] in ('groups', 'pairs'): lab = s['title'].title().replace('Of', 'of')
        else: lab = s['stage'].title().replace('Of', 'of').replace(' · R', ', Round ')
        chapters.append(f"{int(t // 3600) and str(int(t // 3600)) + ':' or ''}{int(t % 3600 // 60):02d}:{int(t % 60):02d} {lab}"); t += round(s['dur'] * L.FPS) / L.FPS
    res = dict(champion=B['names'][B['champ']], runner_up=B['names'][B['runner']], third=B['names'][B['third']],
               groups={"ABCDEFGH"[g]: [B['names'][i] for i in B['groups'][g]] for g in range(8)}, chapters=chapters, duration_s=round(t, 1))
    json.dump(res, open(f"{outdir}/result.json", 'w'), indent=2); print(json.dumps(res, indent=2))
    frame_title(dict(segs[0], lines=[]), 4.0, B).save(os.path.join(HERE, '..', '..', 'media', 'long', f"{spec['id']}_thumb.png"))
    print('done', dst, os.path.getsize(dst) / 1e6, 'MB')

if __name__ == '__main__':
    main()
