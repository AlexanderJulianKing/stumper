import sys; sys.path.insert(0,'tools')
from mk import mk
eng = open('tools/shogi.py').read().split('if __name__')[0]
ts = open('tools/tsume2.py').read().replace("import sys\nsys.path.insert(0, 'tools')\nfrom shogi import *\n", "")
code = eng + "\n" + ts + """
pos = Pos(); pos.turn = 'b'
for sq, p in {(1,2):'k',(1,1):'g',(3,1):'R',(2,2):'p',(5,3):'+B',(2,4):'+P'}.items(): pos.bd[sq] = p
pos.hand['b'] = {'P':1,'N':1,'B':1}
fill_defender_hand(pos)
sols = solutions(pos, 3, {})
print(' '.join(s for s, n in sols))
"""
q = """Tsume shogi (a shogi checkmate problem). Standard shogi rules apply, including the ban on dropping a pawn to give immediate checkmate (uchifuzume) and the ban on having two unpromoted pawns of the same player on one file (nifu). Sente moves first and every Sente move must give check. Gote defends as well as possible, and Gote holds in hand every piece that is neither on the board nor in Sente's hand.

Board (files 9 to 1 from left to right, ranks a to i from top to bottom; upper case = Sente, lower case = Gote, + = promoted, . = empty):

    9  8  7  6  5  4  3  2  1
a   .  .  .  .  .  .  R  .  g
b   .  .  .  .  .  .  .  p  k
c   .  .  .  . +B  .  .  .  .
d   .  .  .  .  .  .  . +P  .
e   .  .  .  .  .  .  .  .  .
f   .  .  .  .  .  .  .  .  .
g   .  .  .  .  .  .  .  .  .
h   .  .  .  .  .  .  .  .  .
i   .  .  .  .  .  .  .  .  .

So Gote has its king on 1b, a gold on 1a and a pawn on 2b; Sente has a rook on 3a, a horse (promoted bishop) on 5c and a tokin (promoted pawn) on 2d. Sente has in hand: one pawn, one knight and one bishop.

Sente can force checkmate in 5 moves (Sente, Gote, Sente, Gote, Sente). What is Sente's first move? Give it in Western shogi notation, for example G*5b for dropping a gold on 5b, or R3a-3b+ for moving a rook from 3a to 3b and promoting."""
expl = """Squares: file 9..1 left to right, rank a..i top to bottom; Sente moves up the board. Gote: K 1b, G 1a, P 2b. Sente: R 3a, horse 5c, tokin 2d; hand P, N, B.
The tempting P*1c would be checkmate at once (1c is protected by the tokin on 2d; the king's squares 2a and 2c... are covered: 2a by the rook, 2c by the tokin; 2b is blocked by Gote's own pawn; nothing can take on 1c), so it is an illegal pawn-drop mate (uchifuzume). Other direct checks (e.g. N*2d is impossible since 2d is occupied; rook moves, other drops) do not mate in 5.
Solution: 1. B*2c! (check from the adjacent diagonal; 2c is protected by the tokin, so the king cannot take; 2a is covered by the rook and 1c by the tokin) — Gote's only legal reply is 1... P2bx2c (the pawn captures the bishop). 2. P*1c+ — now legal, because the king has an escape square on 2b, so the drop is not mate; 1c is protected by the tokin, 2a is covered by the rook, so 2... K1b-2b is forced. 3. N*1d mate (the knight on 1d attacks 2b; 1a holds Gote's gold, 2a and 3a/3b are covered by the rook, 1b by the pawn on 1c, 1c and 3c by the tokin, 2c holds Gote's own pawn, and nothing can capture the knight).
An exhaustive check-only search (verification code: full shogi move generator, validated by perft from the opening position 30 / 900 / 25,470 / 719,731, with uchifuzume and nifu, Gote holding all remaining pieces) finds that B*2c is the only first move that mates within 5 moves and there is no mate in 1 or 3."""
acc = ['B*2c', 'B*23', 'B*2c+', 'Bishop drop 2c', 'Bishop drop at 2c', '23角打', '２三角打', 'B*2三', 'B*2c check']
mk('turn15.json', q, 'text', 'B*2c', acc, expl, code=code, miss=50, wrong='P*1c')
