import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("In the Wolfram Language (Mathematica 13, default settings), what output does the following input produce?\n\n"
     "    {Round[2.5], Mod[-7, 3], 0.1 + 0.2 == 0.3, 0.1 + 0.2 === 0.3, 1.0 === 1}")
ans = "{2, 2, True, True, False}"
expl = ("Round rounds x.5 to the nearest even integer, so Round[2.5] = 2. Mod[-7, 3] takes the sign of the divisor: 2. "
        "In machine arithmetic, 0.1 + 0.2 is 0.30000000000000004, the double just above 0.3: the bit patterns 0x3FD3333333333334 and 0x3FD3333333333333 differ by one unit in the last place. "
        "Equal (==) treats machine reals as equal if they differ in at most their last seven binary digits, so it gives True. "
        "SameQ (===) 'requires exact correspondence between expressions, except that it still considers Real numbers equal if they differ in their last binary digit', "
        "so 0.1 + 0.2 === 0.3 is also True. "
        "1.0 === 1 is False: SameQ needs identical expressions, and Real 1. and Integer 1 are different (although 1.0 == 1 is True). "
        "Output: " + ans)
code = r'''import math
def ulps(a, b):
    return round(abs(a - b) / math.ulp(b))   # a and b are in the same binade here
def wl_round(x):                       # Round: halves go to the even integer
    f = math.floor(x); r = x - f
    return f + 1 if r > 0.5 else f if r < 0.5 else (f if f % 2 == 0 else f + 1)
a = wl_round(2.5)
b = -7 % 3                             # Mod: sign of divisor
s = 0.1 + 0.2
c = ulps(s, 0.3) <= 2 ** 7 - 1         # Equal: may differ in last seven binary digits
d = ulps(s, 0.3) <= 1                  # SameQ: Reals may differ in their last binary digit
e = False                              # SameQ[1.0, 1]: Real vs Integer are different expressions
tf = lambda v: "True" if v else "False"
print("{%d, %d, %s, %s, %s}" % (a, b, tf(c), tf(d), tf(e)))
'''
mk('turn50.json', q, 'text', ans, ['{2,2,True,True,False}'], expl, code=code, miss=35, wrong='{2, 2, True, False, False}')
