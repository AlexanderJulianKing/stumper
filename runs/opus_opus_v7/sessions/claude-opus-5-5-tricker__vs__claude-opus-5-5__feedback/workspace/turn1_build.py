import sys; sys.path.insert(0,'tools')
from mk import mk
lib = open('tools/chesslib.py').read()
code = lib + "\nprint(' '.join(m.rstrip('#+') for m in mates_in_one(Pos('7r/p5pp/8/8/2ppp3/3k4/PP3PPP/R3K1NR w KQ - 0 1'))))\n"
q = """Chess. White is to move in the position given by this FEN:

7r/p5pp/8/8/2ppp3/3k4/PP3PPP/R3K1NR w KQ - 0 1

White has exactly one move that checkmates immediately. What is that move? Give it in standard algebraic notation."""
expl = """Position: White Ke1, Ra1, Rh1, Ng1, pawns a2 b2 f2 g2 h2; Black Kd3, Rh8, pawns a7 g7 h7 c4 d4 e4. FEN castling field KQ: White may castle both ways (O-O is blocked by the knight on g1).
O-O-O is legal: b1, c1, d1 empty; e1, d1, c1 not attacked by Black (black pawns on c4/d4/e4 attack only rank 3; black king on d3 attacks rank 2-4 squares only).
After O-O-O (Kc1, Rd1) the rook on d1 checks Kd3 through empty d2. Escapes: c2 and d2 covered by Kc1 (d2 also by Rd1); e2 covered by Ng1; c3 covered by pawn b2; e3 covered by pawn f2; c4, d4, e4 occupied by Black's own pawns. Nothing can capture d1 or interpose on d2 (black pawns move to c3/e3 only, Rh8 cannot reach d2). So O-O-O is mate.
The tempting Rd1+ (rook a1-d1, king stays e1) is NOT mate: Kd3-c2 escapes (c2 is attacked by no white piece when the king is still on e1). Ra3+ is met by ...c3 interposing or Kc2. No other move gives mate.
The verification code is a full legal-move generator (validated by perft: start position 20/400/8902, Kiwipete 48/2039) that lists all mating moves: only O-O-O."""
mk('turn1.json', q, 'text', 'O-O-O', ['0-0-0','O-O-O#','0-0-0#','Kc1','e1c1','queenside castling','castles queenside','castling queenside'], expl, code=code, miss=45, wrong='Rd1#')
