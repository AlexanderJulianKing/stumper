import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("In the J programming language (J 9.x, default settings), what is displayed when the following sentence is entered?\n\n"
     "    +/ <. 100 * 0.29 0.57 0.58 1.13 4.35")
expl = ("Multiplication is ordinary IEEE double arithmetic, so 100 * 0.29 0.57 0.58 1.13 4.35 gives "
        "28.999999999999996 56.99999999999999 57.99999999999999 112.99999999999999 434.99999999999994. "
        "A naive floor would give 28 56 57 112 434, with sum 687. "
        "However, J's Floor (<.) is tolerant. With the default comparison tolerance ct = 2^-44 (about 5.7e-14), "
        "if y is tolerantly equal to an integer, <. y is that integer. "
        "The implementation is round(y) minus 1 only if round(y) is tolerantly greater than y. "
        "Each product is within about 1e-14 relative of the integer above it, so <. gives 29 57 58 113 435. "
        "+/ of these is 692.")
code = r'''import math
ct = 2.0 ** -44                    # J default comparison tolerance (9!:18 '')
def tolerant_floor(y):             # J's <. : round, then subtract 1 only if tolerantly greater than y
    x = math.floor(0.5 + y)
    tolerantly_equal = abs(x - y) <= ct * max(abs(x), abs(y))
    if x > y and not tolerantly_equal:
        return x - 1
    return x
vals = [0.29, 0.57, 0.58, 1.13, 4.35]
print(sum(tolerant_floor(100 * v) for v in vals))
'''
mk('turn37.json', q, 'number', '692', [], expl, code=code, miss=40, wrong='687')
