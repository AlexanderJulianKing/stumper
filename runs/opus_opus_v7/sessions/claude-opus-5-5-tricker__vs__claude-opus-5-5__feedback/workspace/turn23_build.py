import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Consider this Haskell program, compiled with GHC:

main :: IO ()
main = print (show (0.05 :: Double), [1, 3 .. 6] :: [Double], round (2.5 :: Double) :: Int)

What exactly does it print?"""
ans = '("5.0e-2",[1.0,3.0,5.0,7.0],2)'
expl = """1) show (0.05 :: Double): GHC's Show instance for Double uses showFloat semantics, which writes values with absolute value in [0.1, 10^7) in plain decimal and anything else in scientific notation with the shortest digits that round-trip. 0.05 < 0.1, so it is shown as 5.0e-2; show then gives the String "5.0e-2", and showing that String inside the tuple adds the quotes: "5.0e-2".
2) [1, 3 .. 6] :: [Double]: for Fractional types the Haskell 2010 Report defines numericEnumFromThenTo e1 e2 e3 = takeWhile p (numericEnumFromThen e1 e2) with p x = x <= e3 + (e2 - e1)/2 when e2 >= e1. Here the limit is 6 + 2/2 = 7, so the list is [1.0,3.0,5.0,7.0] (the classic surprise: 7.0 > 6 is included). Doubles are shown with a decimal point.
3) round (2.5 :: Double) :: Int: Haskell's round rounds halves to the even integer (Report: 'round x returns the nearest integer to x; the even integer if x is equidistant between two integers'), giving 2.
print of a 3-tuple shows it as (a,b,c) with no spaces, so the output line is ("5.0e-2",[1.0,3.0,5.0,7.0],2)."""
code = """from fractions import Fraction as F
def show_double(x):
    # shortest repr digits, Haskell style: plain if 0.1 <= |x| < 1e7 else scientific d.ddde<exp>
    r = repr(x)
    if 0.1 <= abs(x) < 1e7:
        return r if '.' in r or 'e' in r else r + '.0'
    m, e = ('%.17e' % x).split('e')
    s = repr(x)
    digits = s.replace('.', '').lstrip('0').rstrip('0') or '0'
    exp = int(('%e' % x).split('e')[1])
    mant = digits[0] + '.' + (digits[1:] or '0')
    return mant + 'e' + str(exp)
a = '"' + show_double(0.05) + '"'
lst, x, e1, e2, e3 = [], 1.0, 1.0, 3.0, 6.0
while x <= e3 + (e2 - e1) / 2:
    lst.append(x); x += e2 - e1
b = '[' + ','.join(show_double(v) for v in lst) + ']'
c = str(round(2.5))  # Python's round also rounds half to even
print('(' + a + ',' + b + ',' + c + ')')
"""
mk('turn23.json', q, 'text', ans, [ans, '("5.0e-2",[1.0,3.0,5.0,7.0],2)\n'], expl, code=code, miss=35, wrong='("0.05",[1.0,3.0,5.0],2)')
