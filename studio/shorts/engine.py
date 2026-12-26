"""Shorts engine: spec.json -> 1080x1920 mp4.

Usage:  python3 engine.py specs/s001.json [--still 1,5,12]
Each format module (formats/<name>.py) provides:
    build(spec)            -> list of segments  {"say": str|None, "min": sec, "pad": sec, "voice": optional, ...}
    setup(ctx)             -> optional, precompute (ctx.timeline ready)
    draw(ctx, t)           -> PIL.Image RGB (W x H)
    sfx(ctx)               -> list of (time, name, gain)   optional
The engine does TTS (edge-tts with word timings), timing, music bed, sfx, encode.
"""
import sys, os, json, math, asyncio, subprocess, importlib, random, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W, H, FPS, SR = 1080, 1920, 30, 44100

# ---------------------------------------------------------------- fonts
FONTS = {
    'anton': 'Anton-Regular.ttf', 'archivo': 'ArchivoBlack-Regular.ttf',
    'inter_black': 'Inter-Black.otf', 'inter_bold': 'Inter-Bold.otf', 'inter_semi': 'Inter-SemiBold.otf',
    'fira_black': 'FiraSans-Black.ttf', 'fira_bold': 'FiraSans-Bold.ttf', 'fira_med': 'FiraSans-Medium.ttf',
    'comic': 'ComicRelief-Bold.ttf', 'mono': 'AnonymousPro-Bold.ttf',
}
_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(HERE, 'fonts', FONTS.get(name, name)), int(size))
    return _fc[k]

# ---------------------------------------------------------------- palettes
PALETTES = {
    'neon':    dict(bg1=(10, 6, 30), bg2=(40, 8, 70), fg=(255, 255, 255), acc=(0, 245, 212), acc2=(255, 46, 136), mut=(150, 140, 190)),
    'sunset':  dict(bg1=(255, 94, 58), bg2=(255, 176, 59), fg=(255, 255, 255), acc=(40, 20, 60), acc2=(255, 240, 120), mut=(255, 220, 200)),
    'ocean':   dict(bg1=(3, 37, 76), bg2=(2, 128, 144), fg=(255, 255, 255), acc=(255, 214, 10), acc2=(0, 255, 200), mut=(160, 210, 230)),
    'paper':   dict(bg1=(250, 244, 230), bg2=(240, 228, 205), fg=(30, 30, 35), acc=(230, 57, 70), acc2=(29, 53, 87), mut=(120, 110, 100)),
    'mint':    dict(bg1=(220, 252, 236), bg2=(160, 240, 205), fg=(15, 40, 35), acc=(255, 90, 95), acc2=(30, 100, 255), mut=(70, 120, 105)),
    'noir':    dict(bg1=(8, 8, 10), bg2=(28, 28, 34), fg=(240, 240, 240), acc=(255, 60, 60), acc2=(255, 200, 0), mut=(130, 130, 140)),
    'candy':   dict(bg1=(255, 200, 221), bg2=(189, 224, 254), fg=(40, 20, 60), acc=(255, 0, 110), acc2=(58, 134, 255), mut=(120, 90, 140)),
    'forest':  dict(bg1=(16, 44, 30), bg2=(44, 90, 60), fg=(245, 240, 220), acc=(255, 190, 70), acc2=(160, 230, 120), mut=(170, 190, 160)),
    'electric':dict(bg1=(20, 20, 255), bg2=(120, 0, 255), fg=(255, 255, 255), acc=(255, 255, 0), acc2=(0, 255, 150), mut=(190, 190, 255)),
    'xmas':    dict(bg1=(96, 6, 22), bg2=(176, 22, 40), fg=(255, 255, 255), acc=(255, 214, 70), acc2=(80, 220, 130), mut=(236, 170, 170)),
    'frost':   dict(bg1=(8, 24, 74), bg2=(38, 98, 170), fg=(255, 255, 255), acc=(255, 214, 70), acc2=(120, 230, 255), mut=(160, 190, 230)),
    'lava':    dict(bg1=(30, 0, 0), bg2=(120, 10, 0), fg=(255, 240, 220), acc=(255, 140, 0), acc2=(255, 220, 80), mut=(200, 130, 110)),
}

def gradient(c1, c2, w=W, h=H, angle=0.0):
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    a = math.radians(angle); t = np.clip(y * math.cos(a) + x * math.sin(a), 0, 1)
    t = t / max(t.max(), 1e-6)
    arr = np.array(c1)[None, None, :] * (1 - t[..., None]) + np.array(c2)[None, None, :] * t[..., None]
    return Image.fromarray(arr.astype(np.uint8), 'RGB')

def lerp(a, b, t): return a + (b - a) * t
def clamp01(x): return max(0.0, min(1.0, x))
def ease_out(t): t = clamp01(t); return 1 - (1 - t) ** 3
def ease_in_out(t): t = clamp01(t); return 3 * t * t - 2 * t * t * t
def ease_back(t, s=1.70158):
    t = clamp01(t) - 1; return t * t * ((s + 1) * t + s) + 1
def mix(c1, c2, t): return tuple(int(lerp(a, b, clamp01(t))) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- text helpers
def wrap(text, fnt, maxw, draw=None):
    draw = draw or ImageDraw.Draw(Image.new('RGB', (1, 1)))
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def fit_text(text, fname, maxw, maxh, start=140, minsize=34, spacing=1.12):
    s = start
    while s > minsize:
        f = font(fname, s); ls = wrap(text, f, maxw)
        if len(ls) * s * spacing <= maxh and all(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(l, font=f) <= maxw for l in ls):
            return f, ls
        s -= 4
    f = font(fname, minsize); return f, wrap(text, f, maxw)

def auto_stroke(fill):
    return (0, 0, 0) if (0.3 * fill[0] + 0.59 * fill[1] + 0.11 * fill[2]) > 110 else (255, 255, 255)

def text_block(draw, text, fname, cx, cy, maxw, maxh, fill, start=140, stroke=0, stroke_fill=None, spacing=1.12, anchor_mid=True, minsize=34):
    stroke_fill = stroke_fill or auto_stroke(fill)
    f, ls = fit_text(text, fname, maxw, maxh, start, minsize, spacing)
    lh = f.size * spacing; y0 = cy - lh * len(ls) / 2 if anchor_mid else cy
    for i, l in enumerate(ls):
        draw.text((cx, y0 + i * lh + lh / 2), l, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=stroke_fill)
    return f, ls, (y0, y0 + lh * len(ls))

def pill(draw, box, fill, r=None, outline=None, width=0):
    x0, y0, x1, y1 = box; r = r if r is not None else (y1 - y0) / 2
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def scaled_paste(base, overlay, cx, cy, scale, maxw=1000):
    if maxw and overlay.size[0] > maxw: scale *= maxw / overlay.size[0]
    if scale <= 0.01: return
    w, h = overlay.size; nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    o = overlay.resize((nw, nh), Image.BILINEAR)
    base.paste(o, (int(cx - nw / 2), int(cy - nh / 2)), o)

def text_sprite(text, fname, size, fill, stroke=0, stroke_fill=None, pad=20):
    stroke_fill = stroke_fill or auto_stroke(fill)
    f = font(fname, size); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

# ---------------------------------------------------------------- captions (word-pop)
def caption(ctx, img, t, cy=1500, fname='archivo', size=86, fill=(255, 255, 255), hi=None, stroke=8, group=3, maxw=940):
    """Draw spoken words around time t, a few words at a time, current word highlighted."""
    hi = hi or ctx.pal['acc']
    if sum(hi) < 300: hi = ctx.pal['acc2'] if sum(ctx.pal['acc2']) >= 300 else (255, 214, 10)
    words = ctx.words
    if not words: return
    idx = None
    for i, w_ in enumerate(words):
        if w_['s'] <= t < w_['e'] + 0.25: idx = i
    if idx is None: return
    seg = words[idx]['seg']
    seg_words = [i for i, w_ in enumerate(words) if w_['seg'] == seg]
    k = seg_words.index(idx); g0 = seg_words[(k // group) * group:(k // group) * group + group]
    d = ImageDraw.Draw(img); f = font(fname, size); sc = auto_stroke(fill)
    txt = [words[i]['w'] for i in g0]
    line = ' '.join(txt)
    if d.textlength(line, font=f) > maxw:
        f = font(fname, int(size * maxw / d.textlength(line, font=f)))
    total = d.textlength(line, font=f); x = W / 2 - total / 2
    for i in g0:
        wd = words[i]['w']; wl = d.textlength(wd, font=f)
        active = i == idx
        pop = 1.0 + (0.12 * (1 - clamp01((t - words[i]['s']) / 0.12)) if active else 0)
        if active and pop > 1.001:
            sp = text_sprite(wd, fname, int(f.size * pop), hi, stroke, sc)
            scaled_paste(img, sp, x + wl / 2, cy, 1.0)
        else:
            d.text((x + wl / 2, cy), wd, font=f, fill=hi if active else fill, anchor='mm', stroke_width=stroke, stroke_fill=sc)
        x += wl + d.textlength(' ', font=f)

# ---------------------------------------------------------------- TTS
async def _tts(text, voice, rate, pitch, out_mp3):
    import edge_tts, ssl, aiohttp
    kw = {}
    if os.path.exists('/root/.ccr/ca-bundle.crt'):
        kw['connector'] = aiohttp.TCPConnector(ssl=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt'))
    if os.environ.get('HTTPS_PROXY'): kw['proxy'] = os.environ['HTTPS_PROXY']
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary', **kw)
    words, buf = [], bytearray()
    async for ch in c.stream():
        if ch['type'] == 'audio': buf.extend(ch['data'])
        elif ch['type'] == 'WordBoundary':
            words.append(dict(w=ch['text'], s=ch['offset'] / 1e7, e=(ch['offset'] + ch['duration']) / 1e7))
    open(out_mp3, 'wb').write(bytes(buf))
    return words

def decode(path, sr=SR):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()

# ---- Kokoro (Apache-2.0, ticari kullanım serbest, yerel çalışır) ----
KOKORO_DIR = '/tmp/kokoro'
_KOK = None
def is_kokoro(voice):
    return bool(voice) and len(voice) > 3 and voice[2] == '_' and voice[:2] in ('af', 'am', 'bf', 'bm')

def _kokoro():
    global _KOK
    if _KOK is None:
        os.makedirs(KOKORO_DIR, exist_ok=True)
        base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
        for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            fp = f'{KOKORO_DIR}/{f}'
            if not os.path.exists(fp) or os.path.getsize(fp) < 1e6:
                subprocess.run(['curl', '-sL', '-o', fp, base + f], check=True)
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            subprocess.run(['pip', 'install', '--break-system-packages', '-q', 'kokoro-onnx', 'soundfile'], check=True)
            from kokoro_onnx import Kokoro
        _KOK = Kokoro(f'{KOKORO_DIR}/kokoro-v1.0.onnx', f'{KOKORO_DIR}/voices-v1.0.bin')
    return _KOK

def _tts_kokoro(text, voice, rate, out_wav):
    import soundfile as sf
    try: speed = 1 + float(str(rate).replace('%', '')) / 100
    except Exception: speed = 1.0
    a, sr = _kokoro().create(text, voice=voice, speed=max(.6, min(1.6, speed)), lang='en-gb' if voice[0] == 'b' else 'en-us')
    sf.write(out_wav, a, sr)
    # kelime zamanları: sesli bölüme harf sayısına göre dağıt (pop altyazı için)
    y = np.abs(a); nz = np.where(y > 0.01)[0]
    s0 = nz[0] / sr if len(nz) else 0; s1 = nz[-1] / sr if len(nz) else len(a) / sr
    ws = text.split(); L = [len(w) + 2 for w in ws]; tot = sum(L) or 1; t = s0; words = []
    for w, l in zip(ws, L):
        d = (s1 - s0) * l / tot; words.append(dict(w=w, s=t, e=t + d * .92)); t += d
    return words

def tts(text, voice, rate='+0%', pitch='+0Hz', cache_dir='/tmp/shorts_tts'):
    os.makedirs(cache_dir, exist_ok=True)
    import hashlib
    h = hashlib.md5(f'{voice}|{rate}|{pitch}|{text}'.encode()).hexdigest()[:16]
    mp3, js = f'{cache_dir}/{h}.mp3', f'{cache_dir}/{h}.json'
    if is_kokoro(voice):
        mp3 = f'{cache_dir}/{h}.wav'
        if not (os.path.exists(mp3) and os.path.exists(js)):
            json.dump(_tts_kokoro(text, voice, rate, mp3), open(js, 'w'))
    if not (os.path.exists(mp3) and os.path.exists(js)):
        for attempt in range(4):
            try:
                words = asyncio.run(_tts(text, voice, rate, pitch, mp3)); break
            except Exception as e:
                if attempt == 3: raise
                import time; time.sleep(2 + attempt * 3)
        json.dump(words, open(js, 'w'))
    y = decode(mp3); words = json.load(open(js))
    # trim leading silence and shift words
    nz = np.where(np.abs(y) > 0.01)[0]
    lead = max(0, nz[0] - int(0.02 * SR)) if len(nz) else 0
    tail = min(len(y), nz[-1] + int(0.08 * SR)) if len(nz) else len(y)
    y = y[lead:tail]; sh = lead / SR
    for w_ in words: w_['s'] = max(0, w_['s'] - sh); w_['e'] = max(0, w_['e'] - sh)
    rms = np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) if np.any(np.abs(y) > 0.01) else 1
    return (y / (rms + 1e-9) * 0.16).astype(np.float32), words

# ---------------------------------------------------------------- synth audio
def env_adsr(n, a=0.005, d=0.1, s=0.0, r=0.1, sr=SR):
    t = np.arange(n) / sr; e = np.ones(n)
    e = np.where(t < a, t / a, np.exp(-(t - a) / max(d, 1e-4)) * (1 - s) + s)
    return e

def tone(freq, dur, kind='sine', decay=0.25, vol=0.3, sr=SR):
    n = int(dur * sr); t = np.arange(n) / sr
    if kind == 'sine': y = np.sin(2 * np.pi * freq * t)
    elif kind == 'tri': y = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * freq * t))
    elif kind == 'square': y = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5
    elif kind == 'pluck':
        y = sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.4 for k in range(1, 6))
    elif kind == 'bell':
        y = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 6) + 0.25 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 10)
    else: y = np.sin(2 * np.pi * freq * t)
    a = int(0.004 * sr); e = np.exp(-t / decay); e[:a] *= np.linspace(0, 1, a)
    return (y * e * vol).astype(np.float32)

def noise(dur, vol=0.2, lp=None, sr=SR, seed=0):
    r = np.random.RandomState(seed); y = r.randn(int(dur * sr))
    if lp:
        a = math.exp(-2 * math.pi * lp / sr); out = np.zeros_like(y); acc = 0.0
        # cheap one-pole lowpass via lfilter-like loop in numpy (scipy if available)
        try:
            from scipy.signal import lfilter; out = lfilter([1 - a], [1, -a], y)
        except Exception:
            for i in range(len(y)): acc = acc * a + y[i] * (1 - a); out[i] = acc
        y = out / (np.abs(out).max() + 1e-9)
    return (y * vol).astype(np.float32)

def note_freq(n): return 440.0 * 2 ** ((n - 69) / 12)

def over(a, b, off=0.0):
    o = int(off * SR); n = max(len(a), o + len(b)); y = np.zeros(n, np.float32)
    y[:len(a)] += a; y[o:o + len(b)] += b; return y

def SFX(name):
    if name == 'tick': return tone(1800, 0.05, 'sine', 0.012, 0.35)
    if name == 'tock': return tone(1200, 0.05, 'sine', 0.012, 0.3)
    if name == 'ding':
        return over(tone(1318.5, 0.9, 'bell', 0.35, 0.35), tone(1975.5, 0.7, 'bell', 0.3, 0.2), 0.08)
    if name == 'buzz': return tone(110, 0.45, 'square', 0.3, 0.25)
    if name == 'pop':
        n = int(0.09 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (900 - 6000 * t) * t) * np.exp(-t * 40) * 0.4).astype(np.float32)
    if name == 'whoosh':
        y = noise(0.45, 0.25, lp=2500, seed=3); n = len(y); e = np.sin(np.linspace(0, np.pi, n)) ** 2
        return (y * e).astype(np.float32)
    if name == 'boom':
        n = int(1.2 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (60 - 20 * t) * t) * np.exp(-t * 3) * 0.6 + noise(1.2, 0.15, lp=400, seed=5) * np.exp(-t * 4)).astype(np.float32)
    if name == 'swoosh_up':
        n = int(0.5 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (300 + 1600 * t) * t) * np.sin(np.linspace(0, np.pi, n)) * 0.12).astype(np.float32)
    if name == 'msg': return over(tone(1567.98, 0.25, 'sine', 0.06, 0.25), tone(2093, 0.17, 'sine', 0.05, 0.2), 0.08)
    if name == 'type':
        return noise(0.03, 0.15, lp=4000, seed=random.randint(0, 99)) * np.linspace(1, 0, int(0.03 * SR)).astype(np.float32)
    if name == 'heartbeat':
        a = tone(55, 0.25, 'sine', 0.08, 0.6); b = tone(50, 0.25, 'sine', 0.08, 0.45)
        return np.concatenate([a, np.zeros(int(0.05 * SR), np.float32), b])
    if name == 'reveal':
        y = np.zeros(10, np.float32)
        for i, n in enumerate([72, 76, 79, 84]): y = over(y, tone(note_freq(n), 0.8, 'bell', 0.4, 0.18), i * 0.07)
        return y
    if name == 'crunch':  # Neuron Snack signature: a little cookie bite
        y = np.zeros(int(0.32 * SR), np.float32)
        for k, (off, g) in enumerate([(0.0, 0.5), (0.05, 0.35), (0.11, 0.42), (0.17, 0.25)]):
            b = noise(0.06, g, lp=3500 - k * 400, seed=11 + k); b = b * np.linspace(1, 0, len(b)) ** 2
            y = over(y, b, off)[:len(y)]
        return y.astype(np.float32)
    if name.startswith('note:'):
        n = int(name.split(':')[1]); return tone(note_freq(n), 0.6, 'bell', 0.35, 0.3)
    if name.startswith('pluck:'):
        n = int(name.split(':')[1]); return tone(note_freq(n), 0.5, 'pluck', 0.22, 0.3)
    return np.zeros(10, np.float32)

# public-domain Christmas tunes as (midi note, beats, chord root) lists, played by the synth itself
CAROLS = {
    # Jingle Bells chorus (James Pierpont, 1857)
    'jingle': (184, [(76, 1, 60), (76, 1, 60), (76, 2, 60), (76, 1, 60), (76, 1, 60), (76, 2, 60), (76, 1, 60), (79, 1, 60), (72, 1.5, 60), (74, .5, 60), (76, 4, 60),
                     (77, 1, 65), (77, 1, 65), (77, 1.5, 65), (77, .5, 65), (77, 1, 60), (76, 1, 60), (76, 1, 60), (76, .5, 60), (76, .5, 60), (79, 1, 67), (79, 1, 67), (77, 1, 67), (74, 1, 67), (72, 4, 60)]),
    # We Wish You a Merry Christmas (traditional English)
    'wish': (168, [(67, 1, 60), (72, 1, 60), (72, .5, 60), (74, .5, 60), (72, .5, 60), (71, .5, 60), (69, 1, 65), (69, 1, 65), (69, 1, 65), (74, 1, 62), (74, .5, 62), (76, .5, 62), (74, .5, 62), (72, .5, 62),
                   (71, 1, 67), (67, 1, 67), (67, 1, 67), (76, 1, 64), (76, .5, 64), (77, .5, 64), (76, .5, 64), (74, .5, 64), (72, 1, 65), (69, 1, 65), (67, .5, 65), (67, .5, 65), (69, 1, 65), (74, 1, 67), (71, 1, 67), (72, 2, 60)]),
    # Deck the Halls (traditional Welsh, 16th century)
    'deck': (176, [(79, 1.5, 60), (77, .5, 60), (76, 1, 60), (74, 1, 67), (72, 1, 60), (74, 1, 67), (76, 1, 60), (72, 1, 60), (74, .5, 67), (76, .5, 67), (77, .5, 67), (74, .5, 67), (76, 1.5, 60), (74, .5, 60), (72, 1, 67), (71, 1, 67), (72, 2, 60),
                   (74, 1.5, 67), (76, .5, 67), (77, 1, 67), (74, 1, 67), (76, 1.5, 60), (77, .5, 60), (79, 1, 60), (74, 1, 67), (76, .5, 60), (78, .5, 62), (79, 1, 67), (81, .5, 62), (83, .5, 62), (84, 1, 60), (83, 1, 67), (81, 1, 62), (79, 2, 67)]),
    # Auld Lang Syne (traditional Scottish tune, 1799)
    'auld': (132, [(67, 1, 60), (72, 1.5, 60), (72, .5, 60), (72, 1, 60), (76, 1, 60), (74, 1.5, 67), (72, .5, 67), (74, 1, 67), (76, 1, 67), (72, 1.5, 60), (72, .5, 60), (76, 1, 60), (79, 1, 60), (81, 3, 65),
                   (81, 1, 65), (79, 1.5, 60), (76, .5, 60), (76, 1, 60), (72, 1, 60), (74, 1.5, 67), (72, .5, 67), (74, 1, 67), (76, 1, 67), (72, 1.5, 65), (69, .5, 65), (69, 1, 65), (67, 1, 67), (72, 3, 60)]),
}

def carol_bed(name, dur):
    bpm, notes = CAROLS[name]; beat = 60 / bpm; n = int(dur * SR); out = np.zeros(n + SR * 2, np.float32); t = 0.0; i = 0
    def put(y, tt):
        s = int(tt * SR)
        if s < n: out[s:s + len(y)] += y[:len(out) - s]
    while t < dur:
        m, b, root = notes[i % len(notes)]
        put(tone(note_freq(m), 0.7, 'bell', 0.28, 0.09), t); put(tone(note_freq(m - 12), 0.4, 'pluck', 0.16, 0.05), t)
        t += b * beat; i += 1
    # bass on the chord roots + sleigh bells on every beat
    t = 0.0; i = 0; k = 0
    while t < dur:
        m, b, root = notes[i % len(notes)]
        put(tone(note_freq(root - 12), 0.35, 'tri', 0.18, 0.07), t); t += b * beat; i += 1
    for k in range(int(dur / beat)):
        y = noise(0.09, 0.05 if k % 2 else 0.03, seed=k % 5); y = np.diff(y, prepend=0).astype(np.float32) * np.exp(-np.arange(len(y)) / (0.022 * SR)).astype(np.float32); put(y, k * beat)
    out = out[:n]; fade = int(min(1.0, dur / 4) * SR); out[-fade:] *= np.linspace(1, 0, fade)
    return out

def music_bed(mood, dur, seed=0, bpm=None):
    """Procedural royalty-free background loop."""
    if mood in CAROLS: return carol_bed(mood, dur)
    r = random.Random(seed); n = int(dur * SR); out = np.zeros(n, np.float32)
    if mood == 'none': return out
    roots = {'pulse': 57, 'chill': 60, 'dark': 45, 'tension': 50, 'happy': 62, 'mystery': 52}
    root = roots.get(mood, 57) + r.choice([0, 2, -2, 3])
    minor = mood in ('dark', 'tension', 'mystery', 'pulse')
    prog = [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]] if minor else [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]]
    r.shuffle(prog[1:])
    bpm = bpm or {'pulse': 118, 'chill': 86, 'dark': 70, 'tension': 96, 'happy': 124, 'mystery': 80}.get(mood, 100)
    beat = 60 / bpm; bar = beat * 4; t = 0.0; bi = 0
    while t < dur:
        ch = prog[bi % len(prog)]
        # pad
        pad_len = min(bar + 0.3, dur - t)
        if pad_len > 0.05:
            for k in ch:
                y = tone(note_freq(root + k), pad_len, 'tri', bar * 0.9, 0.035 if mood != 'dark' else 0.05)
                s = int(t * SR); out[s:s + len(y)] += y[:n - s]
        if mood in ('pulse', 'happy', 'chill', 'mystery'):
            pat = [0, 1, 2, 1, 0, 2, 1, 2] if mood != 'chill' else [0, 2, 1, 2]
            step = beat / 2 if mood != 'chill' else beat
            for j, p in enumerate(pat):
                tt = t + j * step
                if tt >= dur: break
                y = tone(note_freq(root + 12 + ch[p]), 0.4, 'pluck', 0.15, 0.05)
                s = int(tt * SR); out[s:s + len(y)] += y[:n - s]
        if mood in ('pulse', 'happy', 'tension'):
            for j in range(4):
                tt = t + j * beat
                if tt >= dur: break
                kk = tone(55, 0.25, 'sine', 0.07, 0.12)
                s = int(tt * SR); out[s:s + len(kk)] += kk[:n - s]
        if mood == 'dark':
            tt = t
            if tt < dur:
                hb = SFX('heartbeat') * 0.35; s = int(tt * SR); out[s:s + len(hb)] += hb[:n - s]
        bi += 1; t += bar
    fade = int(min(1.0, dur / 4) * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    return out

# ---------------------------------------------------------------- context / timeline
class Ctx: pass

def build_timeline(spec, segs):
    voice = spec.get('voice'); rate = spec.get('rate', '+0%'); pitch = spec.get('pitch', '+0Hz')
    t = float(spec.get('lead', 0.0)); tl, words, clips = [], [], []
    for i, s in enumerate(segs):
        st = t; vdur = 0.0
        if s.get('say'):
            y, ws = tts(s['say'], s.get('voice', voice), s.get('rate', rate), s.get('pitch', pitch))
            off = st + s.get('delay', 0.0)
            clips.append((off, y * s.get('gain', 1.0)))
            for w_ in ws: words.append(dict(w=w_['w'], s=w_['s'] + off, e=w_['e'] + off, seg=i))
            vdur = len(y) / SR + s.get('delay', 0.0)
        dur = max(s.get('min', 0.0), vdur + s.get('pad', 0.35))
        seg = dict(s); seg.update(i=i, start=st, end=st + dur, vdur=vdur); tl.append(seg); t += dur
    return tl, words, clips, t

def seg_at(ctx, t):
    for s in ctx.tl:
        if s['start'] <= t < s['end']: return s, t - s['start']
    return ctx.tl[-1], t - ctx.tl[-1]['start']

# ---------------------------------------------------------------- brand: Neuron Snack mascot "Snacky"
_mascot = {}
def mascot(size=150, blink=False):
    k = (size, blink)
    if k in _mascot: return _mascot[k]
    import importlib.util
    sp = importlib.util.spec_from_file_location('make_brand', os.path.join(HERE, 'brand', 'make_brand.py'))
    mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
    S = 600; im = mb.neuron(S, bg=False); d = ImageDraw.Draw(im)
    cx, cy = S * 0.5, S * 0.55
    for ex in (cx - 0.07 * S, cx + 0.05 * S):
        if blink:
            d.line((ex - 0.04 * S, cy - 0.03 * S, ex + 0.04 * S, cy - 0.03 * S), fill=(20, 10, 30), width=int(0.018 * S))
        else:
            d.ellipse((ex - 0.045 * S, cy - 0.075 * S, ex + 0.045 * S, cy + 0.015 * S), fill=(255, 255, 255))
            d.ellipse((ex - 0.02 * S, cy - 0.045 * S, ex + 0.02 * S, cy - 0.005 * S), fill=(20, 10, 30))
    d.arc((cx - 0.06 * S, cy + 0.0 * S, cx + 0.04 * S, cy + 0.08 * S), 20, 160, fill=(20, 10, 30), width=int(0.016 * S))
    m = im.convert('L').point(lambda v: 255 if v > 12 else 0).filter(ImageFilter.GaussianBlur(1.5))
    rgba = im.convert('RGBA'); rgba.putalpha(m)
    rgba = rgba.resize((size, size), Image.LANCZOS)
    _mascot[k] = rgba; return rgba

def brand_overlay(ctx, fmt, im, t):
    pos = getattr(fmt, 'BRAND_POS', (105, 115))
    if pos is None or not ctx.spec.get('brand', True): return im
    pulse = 0.0
    for rt in ctx.reveals:
        if 0 <= t - rt < 0.6: pulse = max(pulse, math.exp(-(t - rt) * 6) * math.sin((t - rt) * 18 + 1.5))
    sc = 1.0 + 0.25 * abs(pulse); bob = 6 * math.sin(t * 2.4)
    blink = (t % 3.2) < 0.12
    scaled_paste(im, mascot(150, blink), pos[0], pos[1] + bob, sc, maxw=None)
    return im

def render(spec_path, stills=None, out=None):
    spec = json.load(open(spec_path))
    fmt = importlib.import_module('formats.' + spec['format'])
    random.seed(spec.get('seed', 1)); np.random.seed(spec.get('seed', 1) % (2 ** 31))
    ctx = Ctx(); ctx.spec = spec; ctx.pal = dict(PALETTES[spec.get('palette', 'neon')])
    if spec.get('palette_override'): ctx.pal.update({k: tuple(v) for k, v in spec['palette_override'].items()})
    segs = fmt.build(spec)
    ctx.tl, ctx.words, clips, total = build_timeline(spec, segs)
    ctx.total = total + float(spec.get('tail', 0.0))
    if hasattr(fmt, 'setup'): fmt.setup(ctx)
    ctx.total = getattr(ctx, 'total_override', None) or ctx.total
    print(f"[{spec['id']}] {spec['format']} total={ctx.total:.1f}s segs={len(ctx.tl)}")
    ctx.events = list(fmt.sfx(ctx)) if hasattr(fmt, 'sfx') else []
    ctx.reveals = [tt for (tt, name, g) in ctx.events if name in ('ding', 'reveal')]
    ctx.events += [(tt + 0.02, 'crunch', 0.8) for tt in ctx.reveals]
    from formats.common import race_overlay, sub_nudge, series_overlay
    frame = lambda tt: brand_overlay(ctx, fmt, sub_nudge(ctx, series_overlay(ctx, race_overlay(ctx, fmt.draw(ctx, tt), tt), tt), tt), tt)
    sid = spec['id']
    if stills:
        os.makedirs('/tmp/cs', exist_ok=True)
        ims = [frame(min(float(s), ctx.total - 0.05)).resize((270, 480)) for s in stills]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for i, im in enumerate(ims): sheet.paste(im, (270 * i, 0))
        sheet.save(f'/tmp/cs/{sid}.jpg', quality=85); print('still ->', f'/tmp/cs/{sid}.jpg'); return
    # ---- audio
    n = int(ctx.total * SR) + SR; mixv = np.zeros(n, np.float32)
    for off, y in clips:
        s = int(off * SR); mixv[s:s + len(y)] += y[:n - s]
    sfxm = np.zeros(n, np.float32)
    for (tt, name, g) in ctx.events:
        y = SFX(name) * g; s = int(tt * SR)
        if 0 <= s < n: sfxm[s:s + len(y)] += y[:n - s]
    bed = music_bed(spec.get('music', 'pulse'), n / SR, spec.get('seed', 1)) * float(spec.get('music_gain', 1.0))
    bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    # duck under voice
    envv = np.abs(mixv); k = int(0.25 * SR)
    if k > 1:
        from scipy.ndimage import uniform_filter1d   # same box average as np.convolve(..., 'same'), minutes faster
        envv = uniform_filter1d(envv.astype(np.float64), k, mode='constant')
    duck = 1 - 0.55 * np.clip(envv / 0.05, 0, 1)
    master = mixv + sfxm + bed * duck
    master = np.tanh(master * 1.6) / 1.6
    master = master[:int(ctx.total * SR)]
    fo = int(0.3 * SR); master[-fo:] *= np.linspace(1, 0, fo)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    wav = f'/tmp/{sid}.wav'
    pcm = (np.clip(master, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(wav, 'wb') as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(pcm.tobytes())
    # ---- video
    out = out or os.path.join(HERE, 'out', f'{sid}.mp4')
    nf = int(ctx.total * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    # seamless loop: last LOOP seconds cross-fade into the first frame (hook), so replays feel continuous
    LOOP = float(spec.get('loop_fade', 0.4)); first = frame(0.0)
    for f_ in range(nf):
        t_ = f_ / FPS; im = frame(t_)
        if LOOP > 0 and t_ > ctx.total - LOOP:
            im = Image.blend(im, first, clamp01((t_ - (ctx.total - LOOP)) / LOOP))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    sz = os.path.getsize(out) / 1e6
    print(f'done {out} {ctx.total:.1f}s {sz:.1f}MB')

if __name__ == '__main__':
    a = sys.argv[1:]
    st = None
    if '--still' in a:
        i = a.index('--still'); st = a[i + 1].split(','); a = a[:i] + a[i + 2:]
    render(a[0], st)
