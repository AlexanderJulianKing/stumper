import sys; sys.path.insert(0,'tools')
from mk import mk
q = """In CPython 3.12, what is the value of the expression

sum([0.1] * 10)

Give it exactly as Python's repr() would display it."""
expl = """Python 3.12 changed the built-in sum() for floats: the documentation of sum() says 'Changed in version 3.12: Summation of floats switched to an algorithm that gives higher accuracy and better commutativity on most builds', and What's New in Python 3.12 lists 'sum() now uses Neumaier summation' (gh-100425). In CPython 3.12's builtin_sum_impl, the start value 0 (int) is added to the first float normally (giving 0.1); then every further exact float x is added with Neumaier compensation: t = s + x; if |s| >= |x|: c += (s - t) + x else c += (x - t) + s; s = t; and at the end, if c is nonzero and finite, s += c.
For ten copies of 0.1 the naive left-to-right float sum is 0.9999999999999999 (that is what Python 3.11 and earlier print), but the compensated sum is exactly 1.0 (the compensation term recovers the lost low-order bits; it agrees with math.fsum([0.1]*10) == 1.0). So in CPython 3.12 the expression evaluates to 1.0. The verification code reproduces the 3.12 algorithm step by step."""
code = """xs = [0.1] * 10
s = 0 + xs[0]   # int start value + first float (generic add)
c = 0.0
for x in xs[1:]:
    t = s + x
    if abs(s) >= abs(x):
        c += (s - t) + x
    else:
        c += (x - t) + s
    s = t
if c:
    s += c
print(repr(s))
"""
mk('turn6.json', q, 'text', '1.0', ['1', '1.00'], expl, code=code, miss=45, wrong='0.9999999999999999')
