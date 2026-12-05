"""Uniqueness guard. Run BEFORE every upload:  python3 check_unique.py sNNN
Exits 1 (and prints why) if the video repeats anything already used:
  - same spec id or identical mp4 file (md5) already uploaded
  - same or near-same title
  - any question / fact / message / level / hook text that appeared in another spec
  - same style combination (format + palette + background/ui/scene + music) used in the last 30 videos
  - same format as the previous video in the schedule
On success it prints OK and the md5 to store in state.json -> uploads[].md5
"""
import sys, os, json, glob, hashlib, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))

def norm(s):
    s = unicodedata.normalize('NFKD', str(s).lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r'#\w+', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

def texts(spec):
    out = set()
    for k in ('hook', 'hook_say', 'intro_say', 'switch_say', 'reveal_say', 'end_text'):
        if spec.get(k): out.add(norm(spec[k]))
    for q in spec.get('questions', []): out.add(norm(q['q']))
    for f in spec.get('facts', []): out.add(norm(f['say']))
    for m in spec.get('messages', []):
        if len(m['text']) > 14: out.add(norm(m['text']))
    for lv in spec.get('levels', []): out.add(norm(f"{lv.get('base')}|{lv.get('odd')}"))
    for b in spec.get('beats', []): out.add(norm(b['say']))
    for k in ('riddles', 'items', 'cards', 'steps', 'lines'):
        for x in spec.get(k, []): out.add(norm(json.dumps(x, ensure_ascii=False)))
    if spec.get('format') == 'illusion': out.add(norm('scene ' + spec.get('scene', '')))
    return {t for t in out if len(t) > 3}

def style(spec):
    return (spec.get('format'), spec.get('palette'), spec.get('bg_style') or spec.get('ui') or spec.get('scene') or spec.get('melody'), spec.get('music'))

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''): h.update(ch)
    return h.hexdigest()

def main(sid):
    state = json.load(open(os.path.join(HERE, 'state.json')))
    spec = json.load(open(os.path.join(HERE, 'specs', f'{sid}.json')))
    errs = []
    ups = state.get('uploads', [])
    done = [u for u in ups if u.get('video_id')]
    if any(u['id'] == sid for u in done): errs.append(f'{sid} zaten yüklendi')
    mp4 = os.path.join(HERE, '..', '..', 'media', 'shorts', f'{sid}.mp4')
    h = md5(mp4) if os.path.exists(mp4) else None
    if h is None: errs.append('media/shorts dosyası yok')
    if h and any(u.get('md5') == h for u in done): errs.append('aynı video dosyası daha önce yüklendi')
    others = []
    for p in glob.glob(os.path.join(HERE, 'specs', 's*.json')):
        o = json.load(open(p))
        if o['id'] != sid: others.append(o)
    nt = norm(spec['title'])
    for o in others:
        if norm(o.get('title', '')) == nt: errs.append(f"başlık {o['id']} ile aynı")
    mine = texts(spec)
    for o in others:
        dup = mine & texts(o)
        if dup: errs.append(f"{o['id']} ile tekrar eden içerik: {list(dup)[:3]}")
    # style combo vs last 30 specs before this one
    prev = sorted([o for o in others if o['id'] < sid], key=lambda o: o['id'])[-30:]
    if any(style(o) == style(spec) for o in prev): errs.append(f'stil kombinasyonu son 30 videoda kullanıldı: {style(spec)}')
    # previous video = the one before this in the publishing queue (state.json uploads order)
    q = [u for u in ups if u.get('status') in ('pending', 'published') or u.get('video_id')]
    ids = [u['id'] for u in q]
    if sid in ids and ids.index(sid) > 0:
        pu = q[ids.index(sid) - 1]
        if pu.get('format') == spec.get('format'): errs.append(f"sıradaki bir önceki video ({pu['id']}) ile aynı format")
    if errs:
        print('TEKRAR VAR, YÜKLEME:'); [print(' -', e) for e in errs]; sys.exit(1)
    print('OK', h)

if __name__ == '__main__':
    main(sys.argv[1])
