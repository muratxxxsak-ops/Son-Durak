EPNO, TITLE = 17, 'İsimler'
exec(open('/home/claude/apt13/sc.py').read())
def listp(f, t, lt, hi=False):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(16, 16, 22)); d.rectangle([200, 400, 880, 1500], fill=(226, 216, 186))
    d.text((540, 480), 'SAKİN LİSTESİ · 13. KAT', font=F('bold', 40), fill=(40, 30, 26), anchor='mm')
    rows = ['1304 · Erdem ailesi', '1303 · Saadet Hanım', '1302 · boş', '1301 · Yıldız ailesi']
    for i, r in enumerate(rows):
        n = int(len(r) * min(1, max(0, lt * 0.6 - i))); d.text((260, 620 + i * 110), r[:n], font=F('serif', 46), fill=(30, 24, 20))
    if hi:
        d.text((260, 1100), 'Kayıp: Ali Yıldız (8)', font=F('serif', 52), fill=(150, 20, 20)); glow(f, 540, 1120, (255, 80, 60), 300, 60)
def photo(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(20, 16, 14)); d.rectangle([220, 480, 860, 1340], fill=(236, 228, 206)); d.rectangle([260, 520, 820, 1200], fill=(150, 136, 110))
    d.polygon([(820, 1200), (860, 1340), (700, 1340), (820, 1100)], fill=(30, 20, 16)); d.rectangle([300, 540, 520, 1060], fill=(120, 108, 90))
    put(f, spr('child', 420, rim=(240, 220, 180), light=(0, -1), col=(40, 34, 30)), 600, 1170); truck(f, 690, 1110, 0.35)
def truck(f, x, y, s=1.0):
    d = ImageDraw.Draw(f); d.rectangle([x - 90 * s, y - 50 * s, x + 90 * s, y], fill=(170, 30, 26)); d.rectangle([x + 20 * s, y - 90 * s, x + 90 * s, y - 50 * s], fill=(150, 26, 22))
    for wx in (-55, 55): d.ellipse([x + wx * s - 22 * s, y - 22 * s, x + wx * s + 22 * s, y + 22 * s], fill=(20, 20, 20))
SC = [
    dict(u=1, bg='living', k=(0.7, 0.68, 0.66), cast=[('D', 300, 1600), ('K', 720, 1600), ('E', 520, 1600)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=3, bg='living', k=(0.7, 0.68, 0.66), cast=[('D', 300, 1600, [1]), ('K', 720, 1600, [2]), ('E', 520, 1600)], cam=(540, 1150, 1.08, 1.12)),
    dict(u=5, bg='void', fx=lambda f, t, lt: listp(f, t, lt), cam=(540, 900, 1.0, 1.2)),
    dict(u=6, bg='void', fx=lambda f, t, lt: listp(f, t, 10, True), cam=(540, 1000, 1.2, 1.6)),
    dict(u=7, bg='living', k=(0.6, 0.6, 0.65), cast=[('E', 340, 1600, [6]), ('K', 720, 1600)], cam=(540, 1150, 1.05, 1.15)),
    dict(u=9, bg='bedroom', k=(0.6, 0.6, 0.7), cast=[('K', 600, 1650, [8], dict(rarm='raise'))], cam=(560, 1100, 1.05, 1.15)),
    dict(u=11, bg='void', fx=photo, cam=(560, 900, 1.0, 1.4)),
    dict(u=12, bg='bedroom', k=(0.6, 0.6, 0.7), cast=[('K', 600, 1650, [11]), ('E', 320, 1650, [10])], cam=(540, 1150, 1.1, 1.15)),
    dict(u=None, bg='bedroom', k=(0.35, 0.38, 0.5), cast=[('E', 260, 1650), ('K', 520, 1650), ('A', 860, 1680, [13])], cam=(760, 1300, 1.1, 1.6)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 3.0
STING2 = E(LAST) - 1.0
TENSE0 = S(5)
FLICK = lambda t: t > S(12)
SFX = [('creak', S(12) + 0.3), ('creak', S(7) + 2.0)]
