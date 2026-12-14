import time, sympy
from sympy import nextprime
from math import isqrt
p = nextprime(10**30 + 123456789)
q = nextprime(p + 10**8)
N = p * q
print(N, len(str(N)))
t = time.time()
a = isqrt(N)
if a * a < N: a += 1
while True:
    b2 = a * a - N
    b = isqrt(b2)
    if b * b == b2: break
    a += 1
print('fermat', a - b, round(time.time() - t, 3))
t = time.time()
try:
    import signal
    def h(s, f): raise TimeoutError
    signal.signal(signal.SIGALRM, h); signal.alarm(60)
    print('sympy', sympy.factorint(N), round(time.time() - t, 1))
except TimeoutError:
    print('sympy timeout 60s')
