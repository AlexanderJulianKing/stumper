import sys; sys.path.insert(0,'tools')
from mk import mk
code = open('tools/clockverify.py').read()
q = """Chess. This position arose in a game played under the FIDE Laws of Chess, and the FEN below records the game state exactly:

7k/P1p5/8/p7/8/4Q3/8/4K3 w - - 149 90

White, to move, can force checkmate. What is White's first move in the shortest forced win? Give it in standard algebraic notation."""
expl = """White: Ke1, Qe3, Pa7. Black: Kh8, Pc7, Pa5. The halfmove clock is 149: the last 149 half-moves contained no pawn move and no capture.
FIDE Laws, Article 9.6.2 (in force since 2014): the game is drawn (automatically, no claim needed) if any series of at least 75 moves has been made by each player without the movement of any pawn and without any capture, unless the last move resulted in checkmate. 150 consecutive half-moves = 75 moves by each player. So any White move now that is neither a pawn move nor a capture, and is not checkmate, ends the game in a draw at once.
No White move gives immediate mate. Ignoring the clock, the fastest mate would be 1.Qe7! (quiet; against every Black reply 2.a8=Q# or 2.a8=R# follows), but 1.Qe7 is a non-pawn, non-capturing move, so the game is drawn by the 75-move rule as soon as it is played. The same applies to the other clock-ignoring mates in 3 (1.Qe6, 1.Qg5, 1.Qh6+).
White must start with a pawn move or a capture, which resets the count. 1.a8=Q+ forces mate in 3: 1...Kh7 or 1...Kg7 2.Qe6 (any Black move) 3.Qag8#. No other pawn move or capture (a8=R+, a8=B, a8=N, Qxa5, Qxc7) forces mate within 3 moves, so 1.a8=Q is the first move of the shortest forced win.
The verification code (a perft-validated legal move generator with a mate search) excludes every move that is not mate, a pawn move or a capture, and finds the fastest forced mate among the rest: a8=Q."""
acc = ['a8=Q+', 'a8Q', 'a8=Q', 'a8Q+', 'a7-a8=Q', 'a7a8q', 'a8=Q check']
mk('turn20.json', q, 'text', 'a8=Q', acc, expl, code=code, miss=45, wrong='Qe7')
