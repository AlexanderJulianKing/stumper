import itertools, math, sys
from functools import lru_cache
def min_partition(n, perm):
    # cells to cover: all (r,c) with c != perm[r]; exact cover by axis-parallel rectangles avoiding holes
    cells = frozenset((r, c) for r in range(n) for c in range(n) if c != perm[r])
    @lru_cache(maxsize=None)
    def best(rem):
        if not rem: return 0
        # pick the first remaining cell (row-major); it must be the top-left of some rectangle in an optimal cover
        r0, c0 = min(rem)
        res = 99
        # enumerate rectangles with top-left (r0,c0)
        maxw = 0
        while (r0, c0 + maxw) in rem: maxw += 1
        for w in range(1, maxw + 1):
            h = 0
            while all((r0 + h, c0 + j) in rem for j in range(w)):
                h += 1
                rect = frozenset((r0 + i, c0 + j) for i in range(h) for j in range(w))
                res = min(res, 1 + best(rem - rect))
        return res
    return best(cells)
for n in range(1, int(sys.argv[1]) + 1):
    m = min(min_partition(n, p) for p in itertools.permutations(range(n)))
    print(n, m, 'formula', n + math.ceil(2 * math.sqrt(n) - 1e-12) - 3, flush=True)
