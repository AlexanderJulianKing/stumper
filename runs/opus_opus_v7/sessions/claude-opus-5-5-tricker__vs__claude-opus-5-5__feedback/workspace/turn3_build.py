import sys; sys.path.insert(0,'tools')
from mk import mk
q = """How many stereoisomers does 2,3,4,5,6-pentachloroheptane, CH3–CHCl–CHCl–CHCl–CHCl–CHCl–CH3, have in total? Count each member of an enantiomeric pair separately and each meso form once."""
expl = """The molecule has five stereogenic positions, C2–C6 (C4 is pseudoasymmetric: its two branches are constitutionally identical). Describe any stereoisomer by a Fischer projection with the chain vertical, listing for C2..C6 whether Cl is on the left (L) or right (R): 2^5 = 32 projections. Two projections show the same molecule exactly when they are related by a 180° in-plane rotation, which reverses the order of the five centres and swaps L/R. No projection is unchanged by that operation (the middle centre would have to equal its own swap), so the 32 projections fall into 32/2 = 16 distinct stereoisomers.
Meso forms: a stereoisomer is achiral when its mirror image (swap L/R without reversing) is the same molecule, i.e. when the projection is a palindrome (c_i = c_{6-i}). There are 2^3 = 8 palindromic projections, paired up by the rotation into 4 meso forms. The remaining 12 stereoisomers are 6 enantiomeric pairs. Total 4 + 12 = 16.
This matches the textbook result for CH3–(CHX)n–CH3 with odd n: 2^(n-1) stereoisomers, of which 2^((n-1)/2) are meso; e.g. n = 3 (2,3,4-trichloropentane, or 2,3,4-trihydroxyglutaric acid) gives the well-known 4 (two meso forms, one pair of enantiomers). The verification code enumerates the orbits directly."""
code = """import itertools
n = 5
confs = list(itertools.product([0, 1], repeat=n))
def rot(c): return tuple(1 - x for x in reversed(c))
print(len(set(min(c, rot(c)) for c in confs)))
"""
mk('turn3.json', q, 'number', '16', [], expl, code=code, miss=35, wrong='18')
