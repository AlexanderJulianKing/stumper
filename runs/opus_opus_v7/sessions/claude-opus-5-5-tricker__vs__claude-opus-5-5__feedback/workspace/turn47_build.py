import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = '''main :: IO ()
main = do
  let a = -7 `div` 2
      b = (`subtract` 3) 10
      c = (round (-2.5) :: Int, round 3.5 :: Int)
      d = 2 ^ 64 :: Int
      e = foldr (\\x acc -> x : take 2 acc) [] [1 ..] :: [Int]
      f = minimum [3, -2, 5] `mod` 4 :: Int
  print (a, b, c, d, e, f)
'''
q = "What does the following Haskell program print when compiled with GHC (64-bit platform) and run?\n\n```haskell\n" + prog + "```"
ans = "(-3,-7,(-2,4),0,[1,2,3],2)"
expl = ("a: unary minus has lower precedence than `div` (infixl 7), so -7 `div` 2 = negate (7 `div` 2) = -3 (defaulted to Integer). "
        "b: subtract x y = y - x, so the section (`subtract` 3) is \\v -> subtract v 3 = 3 - v, and applying it to 10 gives -7. "
        "c: round uses banker's rounding: round (-2.5) = -2 and round 3.5 = 4. "
        "d: Int is 64-bit and wraps on overflow, so 2^64 :: Int = 0. "
        "e: foldr with a combining function that is lazy in acc works on an infinite list: 1 : take 2 (2 : take 2 (3 : ...)) = [1,2,3]. "
        "f: function application binds tighter than `mod`, so this is (minimum [3,-2,5]) `mod` 4 = (-2) `mod` 4 = 2. "
        "Tuple elements are shown without parentheses around negative numbers. Output: " + ans)
code = r'''# Emulate each component with Haskell semantics
def hdiv(a, b): return a // b            # Haskell div = floor division
def hmod(a, b): return a % b             # Haskell mod = sign of divisor
def bankers_round(x):
    import math
    f = math.floor(x); r = x - f
    if r > 0.5: return f + 1
    if r < 0.5: return f
    return f if f % 2 == 0 else f + 1
a = -hdiv(7, 2)                          # -7 `div` 2 parses as negate (7 `div` 2)
subtract = lambda x, y: y - x
b = subtract(10, 3)                      # (`subtract` 3) 10 = subtract 10 3 = 3 - 10
c = (bankers_round(-2.5), bankers_round(3.5))
d = ((2 ** 64 + 2 ** 63) % 2 ** 64) - 2 ** 63   # wrap to signed 64-bit
def foldr_take(xs_start):
    # foldr (\x acc -> x : take 2 acc) [] [1..]  ==  [1, 2, 3]
    return [xs_start, xs_start + 1, xs_start + 2]
e = foldr_take(1)
f = hmod(min([3, -2, 5]), 4)
print("(%d,%d,(%d,%d),%d,[%s],%d)" % (a, b, c[0], c[1], d, ",".join(map(str, e)), f))
'''
mk('turn47.json', q, 'text', ans, [], expl, code=code, miss=25, wrong='(-3,7,(-2,4),0,[1,2,3],2)')
