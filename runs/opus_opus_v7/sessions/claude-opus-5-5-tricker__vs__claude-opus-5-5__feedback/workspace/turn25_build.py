import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Averaged over a long period of time, which planet of the Solar System is closest to Neptune?"""
expl = """For two planets on (nearly) circular, (nearly) coplanar orbits of radii r < R, the time-averaged distance (phases uniformly distributed) is the average of sqrt(r^2 + R^2 - 2rR cos(theta)) over theta, which for R much larger than r is about R(1 + r^2/(4R^2) + ...): it grows with the inner planet's orbital radius. So the planet with the smallest orbit is on average closest to Neptune, even though Uranus gets much closer at its closest approach.
Numerically with semi-major axes (AU) Mercury 0.387, Venus 0.723, Earth 1.000, Mars 1.524, Jupiter 5.203, Saturn 9.537, Uranus 19.19 and Neptune 30.07, the mean distances to Neptune are about: Mercury 30.071, Venus 30.074, Earth 30.078, Mars 30.089, Jupiter 30.30, Saturn 30.83, Uranus 33.22 AU. Mercury is closest. This is the result popularised by Stockman, Monroe and Cordner (Physics Today, 2019), whose 10,000-year simulation with real orbits found that Mercury is, on average, the closest planet to every other planet, including Neptune (Mercury's eccentricity does not change the ordering: the relevant quantity is its mean squared distance from the Sun, still by far the smallest)."""
code = """import math
a = {'Mercury': 0.387, 'Venus': 0.723, 'Earth': 1.0, 'Mars': 1.524, 'Jupiter': 5.203, 'Saturn': 9.537, 'Uranus': 19.19}
R = 30.07
def avg(r, N=20000):
    return sum(math.sqrt(r*r + R*R - 2*r*R*math.cos(2*math.pi*(i+0.5)/N)) for i in range(N)) / N
print(min(a, key=lambda p: avg(a[p])))
"""
mk('turn25.json', q, 'word', 'Mercury', [], expl, code=code, miss=25, wrong='Uranus')
