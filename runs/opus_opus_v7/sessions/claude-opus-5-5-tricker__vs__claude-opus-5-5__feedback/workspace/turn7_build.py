import sys; sys.path.insert(0,'tools')
from mk import mk
q5 = open('tools/q5.py').read().replace("    __slots__ = ('a', 'b')\n", "")
arr = open('tools/arr5.py').read()
arr = arr.split("print(len(dodeca_verts)")[0] + "ico_planes = [(n[0], n[1], n[2], one) for n in dodeca_verts]\n"
arr = arr.replace("import sys; sys.path.insert(0, 'tools')\nfrom q5 import Q5, PHI\n", "")
arr = arr.replace("    import itertools\n", "")
code = "import itertools\n" + q5 + "\n" + arr + "\nprint(regions3(ico_planes))\n"
q = """Extend each of the 20 faces of a regular icosahedron to a full infinite plane. Into how many regions do these 20 planes divide three-dimensional space?"""
expl = """Place the icosahedron so that its face planes are n·x = 1, where n runs over the 20 vertices of the dual dodecahedron: (±1,±1,±1), (0,±1/φ,±φ), (±1/φ,±φ,0), (±φ,0,±1/φ), φ = (1+√5)/2 (all |n| = √3, so all planes are at the same distance from the centre: a regular icosahedron).
These planes are far from general position (20 planes in general position would give 1+20+190+1140 = 1351 regions): there are 10 pairs of parallel planes and many lines/points where 3 or more planes meet. Count exactly by deletion–restriction: adding a plane H to an arrangement A increases the number of regions by the number of regions into which the lines H∩A' (A' ∈ A, non-parallel, duplicates merged) divide the plane H; and a line arrangement in a plane with n distinct lines has 1 + n + Σ_p (k_p − 1) regions, summing over intersection points p where k_p lines meet. Doing this with exact arithmetic in Q(√5) (verification code) gives 835. Sanity checks of the same code: cube face planes → 27, regular octahedron face planes → 59, dodecahedron face planes → 185; and an independent Monte Carlo count of distinct sign vectors over 2 million random points also finds exactly 835 regions (and 185 for the dodecahedron). (Note: 59 is the number of stellations of the icosahedron, not the number of regions.)"""
mk('turn7.json', q, 'number', '835', [], expl, code=code, miss=35, wrong='1351')
