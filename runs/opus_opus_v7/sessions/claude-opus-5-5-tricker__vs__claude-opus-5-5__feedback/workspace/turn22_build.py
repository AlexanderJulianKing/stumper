import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Islamic inheritance law (faraid), as applied by the four Sunni schools. A woman dies leaving exactly these heirs: her husband, her mother, and her two full sisters. She has no children or grandchildren, her father has died before her, and she has no brothers or other heirs. There are no debts or bequests.

What fraction of the estate does her mother receive? Give it as a fraction in lowest terms."""
expl = """Fixed (Qur'anic) shares: the husband takes 1/2 (no descendants, Qur'an 4:12); two or more full sisters with no descendants, father or brothers take 2/3 together (Qur'an 4:176); the mother takes 1/6 rather than 1/3, because the deceased has two or more siblings (Qur'an 4:11: 'if he had brothers [siblings], his mother has a sixth').
These shares add up to 1/2 + 2/3 + 1/6 = 3/6 + 4/6 + 1/6 = 8/6, more than the estate. In the Sunni schools this is resolved by 'awl (proportional increase of the base): the base 6 is raised to 8, so the husband gets 3/8, the two sisters 4/8 (1/4 each) and the mother 1/8.
Typical wrong answers: 1/6 (forgetting 'awl), 1/3 or 2/9 (forgetting that two sisters reduce the mother to 1/6; with 'awl 1/3 would become 2/9)."""
code = """from fractions import Fraction as F
shares = {'husband': F(1, 2), 'sisters': F(2, 3), 'mother': F(1, 6)}
total = sum(shares.values())
print(shares['mother'] / total if total > 1 else shares['mother'])
"""
mk('turn22.json', q, 'text', '1/8', ['1/8', 'one eighth', '0.125'], expl, code=code, miss=25, wrong='1/6')
