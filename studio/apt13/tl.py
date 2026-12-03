"""python3 tl.py <ep dir> : senaryo -> tts clips -> vo.wav + timeline.json"""
import sys, os, json, asyncio, subprocess, wave, numpy as np
sys.path.insert(0, '/home/claude/apt13'); sys.path.insert(0, '/home/claude/apt13/tts')
from voices import V
from tts import say
D = sys.argv[1]; SR = 48000; os.makedirs(f'{D}/vo', exist_ok=True)
L = [l.rstrip('\n').split('|', 2) for l in open(f'{D}/senaryo.txt') if '|' in l and not l.startswith('#')]
FX = {'Husnu': 'lowpass=f=5200,equalizer=f=220:t=q:w=1:g=3,aecho=0.8:0.3:30:0.1', 'KeremX': 'lowpass=f=2600,aecho=0.8:0.6:60|130:0.4|0.25,tremolo=f=5:d=0.25', 'Kiraci': 'aecho=0.8:0.7:90|180:0.5|0.3,acrusher=bits=10:mix=0.2', 'N': 'aecho=0.8:0.25:40:0.08'}
async def gen():
    for i, (tag, who, txt) in enumerate(L):
        out = f'{D}/vo/{i:02d}.mp3'
        if not os.path.exists(out):
            v, r, p = V[who]; await say(txt.strip(), v, out, r, p)
asyncio.run(gen())
def rd(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
clips = []
for i, (tag, who, txt) in enumerate(L):
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,' + FX.get(who, 'anull')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo/{i:02d}.mp3', '-af', af, '-ar', str(SR), '-ac', '1', f'{D}/vo/{i:02d}.wav'], check=True)
    y = rd(f'{D}/vo/{i:02d}.wav'); y = y / (np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) + 1e-9) * 0.14; clips.append(y)
GAPS = json.load(open(f'{D}/gaps.json')) if os.path.exists(f'{D}/gaps.json') else {}
t = float(GAPS.get('start', 3.0)); lines = []
for i, ((tag, who, txt), y) in enumerate(zip(L, clips)):
    if i: t += float(GAPS.get(str(i), 0.9 if (who == 'N' or L[i - 1][1] == 'N') else 0.45))
    lines.append(dict(i=i, who=who, text=txt.strip(), start=round(t, 3), end=round(t + len(y) / SR, 3))); t += len(y) / SR
TOTAL = t + float(GAPS.get('tail', 4.5)); n = int(TOTAL * SR); Vv = np.zeros(n)
for y, l in zip(clips, lines): s = int(l['start'] * SR); Vv[s:s + len(y)] += y
with wave.open(f'{D}/vo.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(Vv, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(dict(lines=lines, total=TOTAL), open(f'{D}/timeline.json', 'w'), ensure_ascii=False)
for l in lines: print(l['i'], l['who'], l['start'], l['end'])
print('TOTAL', round(TOTAL, 1))
