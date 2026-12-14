import sys
sys.path.insert(0, 'tools')
from mk import mk
board = [".......", ".#.....", ".....#.", "...#...", ".......", ".....#.", "......."]
q = ("The board below has 7 rows and 7 columns. '#' marks a removed square and '.' a remaining square (45 remaining squares).\n\n```\n" + "\n".join(board) + "\n```\n\n"
     "A closed king's tour moves like a chess king, one step horizontally, vertically or diagonally, between remaining squares. "
     "It visits every remaining square exactly once and returns to its starting square, so it is a Hamiltonian cycle of the king's graph on the remaining squares. "
     "Two tours count as the same if they use the same set of moves, so the starting square and direction of travel do not matter. "
     "How many different closed king's tours are there?")
ans = "88838059127"
expl = ("Counted with a frontier (connectivity) transfer DP over the squares in row-major order. "
        "When a square is added, it may join to 0, 1 or 2 already-processed neighbours (W, NW, N and NE king moves). "
        "The state records the degrees of frontier squares and which open path ends are paired. "
        "A square that leaves the frontier must have degree 2, and the cycle may close only at the final square with nothing else open. "
        "Checks: on full boards it gives 16, 2830 and 2462064 Hamiltonian cycles for the 3×3, 4×4 and 5×5 king graphs (the known values). "
        "It matches C brute force for 4×5 (50354) and 4×6 (1003218), agrees with brute force on 120 random small boards with holes (king and rook adjacency), "
        "and gives the same count on the transposed board. Result: " + ans + ".")
code = open('king/verify51.py').read()
mk('turn51.json', q, 'number', ans, [], expl, code=code, miss=35, wrong=None)
