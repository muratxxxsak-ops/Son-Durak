EPNO, TITLE = 28, "Deniz'in Planı"
exec(open('/home/claude/apt13/sc.py').read())
def gear(f, t, lt):
    d = ImageDraw.Draw(f); d.rectangle([0, 0, W, H], fill=(22, 22, 28))
    for x in (260, 420): d.rounded_rectangle([x - 40, 700, x + 40, 1000], 16, fill=(50, 50, 60)); glow(f, x, 700, (255, 240, 200), 90, 90); d = ImageDraw.Draw(f)
    d.rounded_rectangle([560, 820, 760, 920], 14, fill=(30, 30, 34)); d.ellipse([860, 760, 1000, 900], outline=(200, 30, 30), width=26)
    d.line([(930, 900), (930, 1300)], fill=(200, 30, 30), width=6)
def note(f, t, lt): paper(f, ['Yarın gece.', 'Dördüncü vuruşu bekleyin.', 'Ben de geliyorum.'], ease(lt / 6), 300, 950, 40)
SC = [
    dict(u=1, bg='bedroom', k=(0.75, 0.75, 0.8), cast=[('D', 320, 1650)], cam=(540, 1150, 1.0, 1.1)),
    dict(u=6, bg='bedroom', k=(0.75, 0.75, 0.8), cast=[('D', 300, 1650, [1, 3, 5]), ('EM', 760, 1650, [2, 4])], cam=(540, 1150, 1.05, 1.15)),
    dict(u=8, bg='void', fx=gear, cam=(540, 950, 1.0, 1.2)),
    dict(u=11, bg='bedroom', k=(0.75, 0.75, 0.8), cast=[('D', 300, 1650, [8, 10]), ('EM', 760, 1650, [7, 9])], cam=(540, 1150, 1.08, 1.15)),
    dict(u=None, bg='door_in', k=(0.6, 0.6, 0.7), fx=note, cam=(540, 1050, 1.0, 1.3)),
]
def stage(t): return run(SC, t)
STING1 = S(5) + 0.2
STING2 = E(LAST) - 1.5
TENSE0 = S(10)
FLICK = lambda t: False
SFX = [('tap', S(6) + 0.6), ('creak', S(11) + 0.3)]
