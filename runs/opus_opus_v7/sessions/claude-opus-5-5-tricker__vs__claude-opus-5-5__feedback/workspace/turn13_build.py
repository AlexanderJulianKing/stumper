import sys; sys.path.insert(0,'tools')
from mk import mk
src = open('tools/coins.py').read().split("def maxN")[0]
code = src + """
print(next(k for k in range(1, 6) if solvable(14, 0, 0, 1, k, False)))
"""
q = """You have 14 coins that look identical. Exactly one of them is counterfeit; it is either heavier or lighter than a genuine coin, and you don't know which. You also have one extra coin that you know is genuine. Your only tool is a two-pan balance, which shows only whether the left pan is heavier, the right pan is heavier, or they balance; you may put any coins you like on each pan.

You must identify which coin is counterfeit, but you do not need to find out whether it is heavier or lighter. What is the minimum number of weighings that guarantees you can always do this?"""
expl = """Lower bound: with 2 weighings at most 5 coins can be handled (in general, with one known-genuine coin and no need to know heavy/light, n weighings handle at most (3^n+1)/2 coins; for n = 2 that is 5 < 14), so at least 3 weighings are needed.
3 weighings suffice for 14 (Dyson's bound (3^3+1)/2 = 14). Explicit strategy (G = the genuine coin):
W1: coins 1-4 + G vs coins 5-9.
 - Balance: fake is among 10-14. W2: G + 1 + 2 (three known-genuine coins) vs 10, 11, 12. If the right side is heavy, the fake is a heavy one of 10-12 -> W3: 10 vs 11 (heavier one, or 12 if balanced). If the right side is light, same with 'lighter'. If balanced, the fake is 13 or 14 -> W3: 13 vs G: unbalanced -> 13, balanced -> 14 (its type is never learned, which is allowed).
 - Left heavy: fake is a heavy coin among 1-4 or a light coin among 5-9 (9 candidates, each with known direction). W2: 5, 6 + two genuine coins vs 1, 7, 8, 9. Left heavy -> fake is light among 7,8,9 -> W3: 7 vs 8 (lighter one, or 9). Right heavy -> fake is heavy 1 or light 5/6 -> W3: 5 vs 6 (lighter one is fake; if balanced, coin 1). Balanced -> fake is heavy among 2,3,4 -> W3: 2 vs 3 (heavier one, or 4).
 - Right heavy: symmetric to the previous case.
Every branch identifies the coin within 3 weighings, so the minimum is 3. (The famous limits of 12 or 13 coins for 3 weighings apply when the type must be found or when no genuine coin is available; here neither restriction holds.) The verification code is an exhaustive dynamic-programming search over the states (coins of unknown direction, possibly-heavy coins, possibly-light coins, available genuine coins) and confirms 14 coins need exactly 3 weighings."""
mk('turn13.json', q, 'number', '3', [], expl, code=code, miss=35, wrong='4')
