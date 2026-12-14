import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("In the J programming language (J 9.x, default settings), what is displayed when the following sentence is entered?\n\n"
     "    +/ -:@+/\"1 i.\"0 ] 1 2 3 4")
expl = ("Modifiers (adverbs and conjunctions) bind from the left, so -:@+/\"1 means ((-:@+)/)\"1. This is NOT halve-of-sum. "
        "The dyadic verb -:@+ is x f y = -: (x + y) = (x+y)/2, and / inserts it between the items of each row, right to left. "
        "i.\"0 ] 1 2 3 4 applies i. to each atom, giving 0, 0 1, 0 1 2 and 0 1 2 3. These results have different lengths, so they are assembled into a 4x4 table padded with fill 0: "
        "0 0 0 0 / 0 1 0 0 / 0 1 2 0 / 0 1 2 3. "
        "Inserting f along each row: row 1 gives 0. Row 2: 0 f (1 f (0 f 0)) = 0 f (1 f 0) = 0 f 0.5 = 0.25. "
        "Row 3: 0 f (1 f (2 f 0)) = 0 f (1 f 1) = 0 f 1 = 0.5. Row 4: 0 f (1 f (2 f 3)) = 0 f (1 f 2.5) = 0 f 1.75 = 0.875. "
        "+/ of 0 0.25 0.5 0.875 is 1.625.")
code = r'''from fractions import Fraction
rows = [list(range(n)) for n in (1, 2, 3, 4)]          # i."0 ] 1 2 3 4
width = max(len(r) for r in rows)
table = [r + [0] * (width - len(r)) for r in rows]      # framing fill with 0
def f(x, y):                                            # dyadic -:@+  : halve of (x + y)
    return Fraction(x + y, 2)
def insert(v):                                          # f/ : right-to-left insert
    acc = Fraction(v[-1])
    for x in reversed(v[:-1]):
        acc = f(x, acc)
    return acc
res = sum(insert(r) for r in table)                     # +/ over the per-row results
print(float(res))
'''
mk('turn34.json', q, 'number', '1.625', [], expl, code=code, miss=40, wrong='5')
