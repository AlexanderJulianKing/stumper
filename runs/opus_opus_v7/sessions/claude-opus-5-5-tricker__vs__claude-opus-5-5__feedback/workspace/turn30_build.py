import sys; sys.path.insert(0,'tools')
from mk import mk
spec = "Ke2 Ad1 Af3 Rd3 Rd10 Ca5 Cg2 Hb1 Eg4 Pa7 Pc5 Pi4 Pe8 kf9 ae10 ad8 ce7 rh2 hc9 eg10 pi6"
code = open('tools/janggi.py').read().split('if __name__')[0] + f"""
b = board("{spec}")
print(len(legal(b, 'cho')))
"""
q = """Janggi (Korean chess), standard rules. Files are labelled a–i from left to right and ranks 1–10 from bottom to top. Cho plays from the bottom (its palace is d1–f3) and Han from the top (its palace is d8–f10); each palace has its two diagonal lines. Upper-case letters are Cho pieces and lower-case letters are Han pieces: K/k = general, A/a = guard, E/e = elephant, H/h = horse, R/r = chariot, C/c = cannon, P/p = soldier. A dot is an empty point.

10  . . . R a . e . .
 9  . . h . . k . . .
 8  . . . a P . . . .
 7  P . . . c . . . .
 6  . . . . . . . . p
 5  C . P . . . . . .
 4  . . . . . . E . P
 3  . . . R . A . . .
 2  . . . . K . C r .
 1  . H . A . . . . .
    a b c d e f g h i

It is Cho's turn. How many legal moves does Cho have? (Do not count passing.)"""
expl = """Janggi rules used: generals and guards move one step along palace lines (including the palace diagonals); horses move like xiangqi horses (blocked by a piece on the orthogonal first step); elephants move one point orthogonally then two points diagonally outward (net (2,3)), blocked if either intermediate point is occupied, and may go anywhere (no river); chariots move like rooks and also along palace diagonals; cannons must jump exactly one piece (the screen) both to move and to capture, the screen may not be a cannon and a cannon cannot capture a cannon, and cannons may also move along palace diagonals; soldiers move one point forward or sideways anywhere (no river), and inside the enemy palace also diagonally forward along its diagonals; a move may not leave one's own general attacked. Generals facing each other is not an issue here (different files).
Cho's legal moves:
- Chariot d3 (palace corner; its diagonal is blocked by its own general): a3, b3, c3, d2, d4, d5, d6, d7, d8 (capturing the guard) = 9. Not e3: a piece on e3 would become the screen between Han's cannon e7 and Cho's general e2.
- Cannon a5: over the screen c5 to d5, e5, f5, g5, h5, i5; over the screen a7 to a8, a9, a10 = 9. a5-e5 is legal because a cannon cannot serve as a screen for Han's cannon on e7. (It cannot move down the a-file: no screen.)
- Chariot d10 (corner of Han's palace): a10, b10, c10, e10 (captures guard), d9, d8 (captures guard), and along the palace diagonal e9, f8 = 8.
- General e2 (palace centre): e1, e3, d2, f2, f1 = 5 (d1, d3, f3 are own pieces; e3 is safe since there is no screen between e7 and e3; f2 is safe since the cannon g2 blocks Han's chariot).
- Elephant g4: d2, d6, e1, e7 (captures cannon), i7 = 5 (the move to i1 is blocked by the chariot on h2; other targets are off the board).
- Horse b1: a3, c3, d2 = 3. Soldier c5: c6, b5, d5 = 3. Soldier e8: e9, d8 (captures guard), f8 = 3 (e8 is not on a palace diagonal). Guard d1: d2, e1 = 2. Soldier a7: a8, b7 = 2. Soldier i4: i5, h4 = 2. Guard f3: f2 = 1 (f3-e3 would be a screen).
- Cannon g2: 0. It is pinned: Han's chariot h2 would attack the general along rank 2 if the cannon left the rank, and every cannon move along rank 2 also leaves g2.
Total 9+9+8+5+5+3+3+3+2+2+2+1+0 = 52. The verification code is a Janggi move generator implementing exactly these rules."""
mk('turn30.json', q, 'number', '52', [], expl, code=code, miss=35, wrong=None)
