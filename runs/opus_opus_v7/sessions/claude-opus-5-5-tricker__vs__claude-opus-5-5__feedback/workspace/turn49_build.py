import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("A 9×9 game of Go has ended. Both players have passed, every neutral point that can be filled has been filled, "
     "and the players agree that every stone on the board is alive (there are no dead stones). No stones were captured during the game. "
     "X = Black, O = White, . = empty.\n\n"
     "```\n    A B C D E F G H J\n 9  . . O X . . . . .\n 8  . . O X . . . . .\n 7  . . O X . . . . .\n 6  . . O X . . . . .\n"
     " 5  . . O X . . . . .\n 4  . . O X . . . . .\n 3  O O O X X X X . .\n 2  X X X O O O X . .\n 1  . X . O . O X . .\n```\n\n"
     "Under the Japanese Rules of Go (1989), how many points of territory does Black have?")
expl = ("The large black group (D3–D9, E3, F3, G1–G3) surrounds 36 empty points: E4–J9 (30) and H1–J3 (6). "
        "In the lower-left corner, the black stones A2, B2, C2 and B1 and the white stones D1, D2, E2, F2 and F1 are in seki. "
        "Black's inner group has exactly two liberties, its eye at A1 and the shared point C1. White's inner group has two, its eye at E1 and C1. "
        "Whoever fills C1 puts both groups in atari, and the opponent then captures by playing in the filler's eye. "
        "Neither side can play in the other's eye, since that would be suicide. "
        "Japanese Rules 1989, Article 8: living stones that possess dame (here C1) are in seki, "
        "and eye points surrounded by stones in seki (A1 for Black, E1 for White) are not territory. "
        "So Black's territory is 36 (not 37), and White's is A4–B9 = 12.")
code = r'''BOARD = ["..OX.....","..OX.....","..OX.....","..OX.....","..OX.....","..OX.....","OOOXXXX..","XXXOOOX..",".X.O.OX.."]
N = 9
def nb(r, c):
    return [(a, b) for a, b in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)) if 0 <= a < N and 0 <= b < N]
def flood(start, ok):
    g = {start}; st = [start]
    while st:
        x = st.pop()
        for y in nb(*x):
            if y not in g and ok(y): g.add(y); st.append(y)
    return g
regions = []; seen = set()
for r in range(N):
    for c in range(N):
        if BOARD[r][c] == '.' and (r, c) not in seen:
            g = flood((r, c), lambda y: BOARD[y[0]][y[1]] == '.')
            seen |= g
            border = {BOARD[y[0]][y[1]] for x in g for y in nb(*x) if BOARD[y[0]][y[1]] != '.'}
            regions.append((g, border))
dame = set().union(*[g for g, b in regions if len(b) == 2])
# groups that possess (touch) a dame point are in seki (Japanese Rules 1989, Art. 8)
seki_stones = set()
for p in dame:
    for y in nb(*p):
        if BOARD[y[0]][y[1]] != '.':
            col = BOARD[y[0]][y[1]]
            seki_stones |= flood(y, lambda z, col=col: BOARD[z[0]][z[1]] == col)
black_territory = 0
for g, b in regions:
    if b == {'X'}:
        surrounding = {y for x in g for y in nb(*x) if BOARD[y[0]][y[1]] == 'X'}
        if not (surrounding & seki_stones):
            black_territory += len(g)
print(black_territory)
'''
mk('turn49.json', q, 'number', '36', [], expl, code=code, miss=30, wrong='37')
