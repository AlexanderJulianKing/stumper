import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("A 100×100 grid of unit squares is given. Matilda places rectangular tiles on the grid. "
     "Each tile's sides lie on grid lines, tiles may have different sizes, and every unit square is covered by at most one tile. "
     "She wants each row and each column of the grid to contain exactly one unit square that is covered by a tile. "
     "What is the minimum number of tiles she needs?")
expl = ("This is not IMO 2025 Problem 6. There, each row and column must have exactly one uncovered square, and the answer for 100×100 would be 117. "
        "Here each row and each column must contain exactly one covered square. "
        "So the covered squares are 100 squares, one in each row and each column. "
        "A tile of size a×b covers a·b squares spread over a rows and b columns. Since each row may contain only one covered square, b = 1, and likewise a = 1. "
        "So every tile is a single unit square, and exactly 100 squares must be covered: the number of tiles is exactly 100 (for example, tiles on the main diagonal).")
code = r'''n = 100
# covered cells form a permutation matrix; any tile spanning 2+ rows or columns would put
# two covered cells in one row/column, so every tile is 1x1 and there are exactly n of them
print(n)
'''
mk('turn48.json', q, 'number', '100', [], expl, code=code, miss=30, wrong='117')
