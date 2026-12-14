import sys; sys.path.insert(0,'tools')
from mk import mk
lib = open('tools/xq.py').read()
spec = "kd10 ae9 af10 ec10 ce7 ca1 rh9 hg10 pc4 Kd1 Af1 Ee3 Eg5 Hd5 Hg3 Rb6 Pa7 Pf7 Ci5"
code = lib + '''
def board(spec):
    b = {}
    for tok in spec.split():
        p, s = tok[0], tok[1:]
        b[("abcdefghi".index(s[0]), int(s[1:]) - 1)] = p
    return b
b = board("%s")
print(len(legal(b, 'r')))
''' % spec
q = """Xiangqi (Chinese chess), standard rules. Red is to move in this position. Files are labelled a–i from left to right and ranks 1–10 from bottom to top; Red's palace is d1–f3 and Black's palace is d8–f10, and the river lies between ranks 5 and 6.

Upper-case letters are Red pieces and lower-case letters are Black pieces: K/k = general, A/a = advisor, E/e = elephant, H/h = horse, R/r = chariot, C/c = cannon, P/p = soldier. A dot is an empty point.

10  . . e k . a h . .
 9  . . . . a . . r .
 8  . . . . . . . . .
 7  P . . . c P . . .
 6  . R . . . . . . .
 5  . . . H . . E . C
 4  . . p . . . . . .
 3  . . . . E . H . .
 2  . . . . . . . . .
 1  c . . K . A . . .
    a b c d e f g h i

How many legal moves does Red have in this position?"""
expl = """Neither side is in check. Red's pieces and their legal moves (a move is illegal if it leaves the Red general attacked, including the 'flying general' rule that the two generals may not face each other on an open file):
- Chariot b6: b7,b8,b9,b10, b5,b4,b3,b2, a6, c6..i6 = 16. NOT b1: a piece on b1 would become the screen between the black cannon a1 and the Red general d1 (b1, c1 otherwise empty), putting Red in check.
- Cannon i5: i6..i10 (5), i4..i1 (4), h5 (1) = 10 (no capture: along rank 5 the screen g5 is followed by empty f5, e5 and Red's own horse d5).
- Horse g3 (legs f3, h3, g4, g2 all empty): e2, e4, i2, i4, f5, h5, h1 = 7 (f1 is Red's own advisor).
- Horse d5: 0. It is the only piece between the generals on the d-file (d1 and d10), and every horse move leaves the d-file, so each would expose the generals to each other.
- Elephant e3: c5, g1 = 2 (g5 is Red's own elephant). NOT c1: it would become a screen between cannon a1 and general d1.
- Elephant g5: i3 = 1 (e3 own piece; e7 and i7 are across the river).
- Advisor f1: e2 = 1.
- General d1: d2 = 1 (still blocked from d10 by the horse on d5). NOT e1: the black cannon e7 attacks e1 using the Red elephant on e3 as its screen (e6, e5, e4, e2 empty). c1 is outside the palace.
- Soldier a7 (across the river): a8, b7 = 2.
- Soldier f7: f8, e7 (capturing the cannon), g7 = 3.
Total 16+10+7+0+2+1+1+1+2+3 = 43.
The verification code is a full xiangqi move generator (validated by perft from the opening position: 44, 1920, 79666) and counts Red's legal moves."""
mk('turn4.json', q, 'number', '43', [], expl, code=code, miss=55, wrong='52')
