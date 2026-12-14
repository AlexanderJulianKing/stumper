import sys; sys.path.insert(0,'tools')
from mk import mk
import importlib.util
src = open('arc/task1.py').read()
ns = {}
exec(src.split("for e in ex:")[0].replace("import sys; sys.path.insert(0, 'tools')\nfrom arc1 import *\n", ""), ns)
ex, test = ns['ex'], ns['test']
exec(open('tools/arc1.py').read(), ns)
apply_, fmt_ = ns['apply'], ns['fmt']
def grid(s): return [list(map(int, r)) for r in s.split('\n')]
parts = []
for i, e in enumerate(ex, 1):
    out = '\n'.join(''.join(map(str, r)) for r in apply_(grid(e)))
    parts.append(f"Example {i}\nInput:\n{e}\nOutput:\n{out}")
ans = fmt_(apply_(grid(test)))
q = ("Each example below shows an input grid and the output grid produced from it by the same fixed rule. Each digit is one cell; 0 is empty background.\n\n"
     + "\n\n".join(parts)
     + f"\n\nTest input:\n{test}\n\nApply the same rule to the test input. Give the output grid as its ten rows of digits, top row first, separated by '/' characters (e.g. 0000000000/0111110000/...).")
expl = """Rule: a 'box' is a closed rectangular outline of 1s with an empty-of-1s interior. A box whose interior contains exactly one non-zero cell (a 'seed') has its whole interior filled with the seed's colour. A box whose interior contains two or more seeds keeps its interior but its outline is recoloured 5. A box with no seed is erased (its outline becomes 0). Everything that is not part of a box (e.g. the solid 2x2 block of 1s and the loose 2 in Example 2) is unchanged.
Check: Ex.1 has three one-seed boxes (seeds 3, 7, 2): all filled. Ex.2: the top box has two seeds (4, 6): outline -> 5, interior unchanged; the lower box has no seed: erased; the 2x2 solid block and the 2 outside are unchanged. Ex.3: boxes with one seed (8, 4) are filled; the 3x3 box with an empty interior is erased; the bottom-right box has two seeds of the same colour (9, 9): outline -> 5, so 'two or more seeds' counts seeds, not colours.
Test: top-left box (rows 2-5, columns 2-6) contains two seeds (3, 3) -> outline becomes 5, the 3s stay; the small 3x3 box at the right of rows 3-5 has no seed -> erased; bottom-left box contains one seed 6 -> interior all 6; bottom-right box contains one seed 8 -> interior all 8.
Output: """ + ans
code = open('tools/arc1.py').read() + f"\ntest = {test!r}\nprint(fmt(apply([list(map(int, r)) for r in test.split(chr(10))])))\n"
mk('turn18.json', q, 'text', ans, [ans.replace('/', ' '), ans.replace('/', '\n')], expl, code=code, miss=45, wrong=None)
print(q)
