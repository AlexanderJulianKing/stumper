import sys; sys.path.insert(0,'tools')
from mk import mk
lib = open('tools/chesslib.py').read()
code = lib + """
p = Pos('6k1/5ppp/8/8/8/1N6/r1K5/n7 w - - 0 50')
k = king_sq(p, 'w')
checkers = []
for s, pc in p.b.items():
    if color(pc) == 'b':
        q = p.copy(); q.b = {ss: pp for ss, pp in p.b.items() if color(pp) == 'w' or ss == s}
        if attacked(q, k, 'b'): checkers.append((pc, name(s)))
assert sorted(checkers) == [('n', 'a1'), ('r', 'a2')]
# knight on a1 can only have come from b3 or c2 (both occupied by White units that did not move on Black's turn),
# so it arrived by promotion; the rook check is discovered, so the promoting pawn vacated b2: b2xa1=N.
pre = Pos('6k1/5ppp/8/8/8/1N6/rpK5/R7 b - - 0 49')
assert not in_check(pre, 'w') and not in_check(pre, 'b')
mv = [m for m in legal(pre) if mstr(pre, m).startswith('bxa1=N')]
q = make(pre, mv[0])
assert sorted(q.b.items()) == sorted(p.b.items())
print('bxa1=N')
"""
q = """Chess. The following position arose in a legal game, and it is White's turn to move.

White: King c2, Knight b3.
Black: King g8, Rook a2, Knight a1, pawns f7, g7, h7.

What was Black's last move? Give it in algebraic notation."""
expl = """White's king on c2 is in double check: from the knight on a1 (a1-c2 is a knight move) and from the rook on a2 along the second rank (b2 is empty).
A double check can only arise from a move that gives check with the moved unit and at the same time uncovers a second line. Neither check can have existed before Black's move (White cannot have been in check with Black to move).
- The knight on a1 must have arrived on Black's last move (otherwise its check was already there). A knight reaches a1 only from b3 or c2, but b3 holds White's knight and c2 White's king, and White units do not move on Black's turn. So the knight did not make a knight move: it appeared on a1 by promotion.
- The rook's check along the 2nd rank must have been uncovered by that same move, so the square b2 was vacated. A pawn on b2 promoting on a1 does exactly this: b2xa1=N, capturing a White unit that stood on a1. (Before it, the pawn on b2 blocked the rook and attacked only a1 and c1, so White was not in check.)
- Alternatives fail: a pawn on a2 could not have promoted on a1 (a2 is occupied by Black's rook now); a rook move to a2 would leave the knight's check pre-existing; a rook coming from b2 would have been checking c2 already.
So Black's last move was the pawn capture from b2 to a1 with promotion to a knight: bxa1=N (b2xa1=N+). The verification code checks the two checkers and replays b2xa1=N from the predecessor position."""
acc = ['b2xa1=N', 'bxa1=N+', 'b2xa1=N+', 'bxa1N', 'b2xa1N', 'bxa1(N)', 'b2xa1=N check', 'b2-a1=N', 'bxa1=N#']
mk('turn26.json', q, 'text', 'bxa1=N', acc, expl, code=code, miss=30, wrong='Rb2-a2')
