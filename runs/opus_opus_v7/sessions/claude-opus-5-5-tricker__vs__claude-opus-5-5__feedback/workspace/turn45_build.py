import sys
sys.path.insert(0, 'tools')
from mk import mk
grid = ['............','............','..#.........','............','.....#......','......#.....','............','.........#..','............','............']
q = ("The grid below has 10 rows and 12 columns. '#' marks a removed cell and '.' a remaining cell (116 remaining cells).\n\n```\n" + "\n".join(grid) + "\n```\n\n"
     "A tour is a closed path that moves between orthogonally adjacent remaining cells, visits every remaining cell exactly once, and returns to its starting cell. "
     "In other words, it is a Hamiltonian cycle of the grid graph of remaining cells. Two tours count as the same if they use the same set of cell-to-cell steps, "
     "so the starting cell and the direction of travel do not matter. How many different tours are there?")
ans = "66842452149"
expl = ("Counted with a broken-profile ('plug') transfer DP over the cells in row-major order. "
        "The state is the connectivity labels of the 13 plugs on the frontier: 12 down-plugs and 1 right-plug. Each remaining cell must use exactly two of its four sides, "
        "removed cells use none, fragments merge when two plugs meet, and closing a loop is allowed only at the last remaining cell with no other plugs open. "
        "Checks: the DP reproduces the known counts for full 2n×2n grids (1, 6, 1072, 4638576, 467260456608 for n = 1..5). "
        "It agrees with brute-force enumeration on 200 random small grids with holes, and gives the same result on the transposed and mirrored grid. "
        "The count for this grid is " + ans + " (about 6.7×10^10, so direct enumeration is infeasible).")
code = open('plug/verify45.py').read()
mk('turn45.json', q, 'number', ans, [], expl, code=code, miss=40, wrong=None)
