import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("Four identical coins lie flat on a table with their centres at the corners of a square, each coin touching its two neighbours. "
     "A fifth identical coin rolls without slipping around the outside of this group, always touching at least one of the four coins, "
     "until it returns to its starting position. How many rotations about its own centre (relative to the table) does the rolling coin make? "
     "Give the answer as a fraction in lowest terms.")
expl = ("Let r be the radius. While the moving coin rolls on one fixed coin, its centre moves on a circle of radius 2r about that coin's centre. "
        "Rolling on an equal coin, it turns through twice the angle its centre sweeps. "
        "It changes from one fixed coin to the next when it touches both, and the three centres then form an equilateral triangle, so each tangency arc excludes 60° on each side. "
        "At each corner of the square the outward arc is therefore 360° − 90° (interior angle) − 60° − 60° = 150°. "
        "Over four coins the centre sweeps 600°, so the coin turns 1200° = 10/3 rotations.")
code = r'''from fractions import Fraction
n = 4
interior = Fraction(180 * (n - 2), n)          # 90 degrees for a square
arc_per_coin = 360 - interior - 60 - 60        # degrees swept by the moving centre around each fixed coin
total_centre = n * arc_per_coin
rotations = Fraction(2 * total_centre, 360)    # equal radii: coin turns twice the swept angle
print(rotations)
'''
mk('turn67.json', q, 'text', '10/3', ['3 1/3', '3⅓'], expl, code=code, miss=8, wrong='4')
