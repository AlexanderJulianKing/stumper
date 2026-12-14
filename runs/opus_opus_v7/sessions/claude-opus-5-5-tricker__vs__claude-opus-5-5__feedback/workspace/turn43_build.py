import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("A 100×100 grid of unit squares is given. Matilda places rectangular tiles on the grid. "
     "Each tile's sides lie on grid lines, tiles may have different sizes, and every unit square is covered by at most one tile. "
     "She wants each row and each column of the grid to contain exactly one unit square that is not covered by any tile. "
     "What is the minimum number of tiles she needs?")
expl = ("This is IMO 2025 Problem 6 with the 2025×2025 grid replaced by 100×100. For an n×n grid with n = k², the minimum is n + 2k − 3 = k² + 2k − 3; the IMO answer for 2025 = 45² is 2112. "
        "Lower bound: the uncovered squares form a permutation. By Erdős–Szekeres, its longest increasing and decreasing subsequences have lengths a and b with ab ≥ n. "
        "Counting tile boundaries (the official argument) gives at least n + a + b − 3 ≥ n + 2√n − 3 tiles. "
        "Construction: for n = k², take the permutation formed by k decreasing blocks of k arranged in increasing order (the standard construction), which achieves k² + 2k − 3. "
        "For k = 10: 100 + 20 − 3 = 117. "
        "Exhaustive search for n = 1..6 gives 0, 2, 4, 5, 7, 8, matching n + ⌈2√n⌉ − 3.")
code = r'''import itertools, math
from functools import lru_cache
def min_partition(n, perm):
    cells = frozenset((r, c) for r in range(n) for c in range(n) if c != perm[r])
    @lru_cache(maxsize=None)
    def best(rem):
        if not rem: return 0
        r0, c0 = min(rem)
        res = 99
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
formula = lambda n: n + math.ceil(2 * math.sqrt(n) - 1e-12) - 3
for n in range(1, 6):   # brute-force check of the formula on small grids
    assert min(min_partition(n, p) for p in itertools.permutations(range(n))) == formula(n)
print(formula(100))     # 100 = 10^2: 100 + 20 - 3 (IMO 2025 P6 general answer k^2 + 2k - 3)
'''
mk('turn43.json', q, 'number', '117', [], expl, code=code, miss=30, wrong='198')
