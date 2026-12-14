import sys; sys.path.insert(0,'tools')
from mk import mk
lib = open('tools/cip.py').read().split('if __name__')[0]
code = lib + """
c2 = rs(['CH3','H','C1','C3'], '@@', ['C1','C3','CH3','H'])
c4 = rs(['C3','H','Cl','C5'], '@', ['Cl','C3','C5','H'])
c1 = rs(['C6','H','C2','O'], '@@', ['O','C2','C6','H'])
print('(1%s,2%s,4%s)' % (c1, c2, c4))
"""
q = """A compound is given by the isomeric SMILES

C[C@@H]1C[C@H](Cl)CC[C@@H]1O

It is a stereoisomer of 4-chloro-2-methylcyclohexan-1-ol (ring numbered so that C1 carries the OH, C2 the methyl group and C4 the chlorine). Give the CIP descriptors of its three stereocentres in the form (1?,2?,4?)."""
expl = """SMILES atoms in order: CH3; C2 ([C@@H], opens ring bond 1); C3; C4 ([C@H], branch Cl); C5; C6; C1 ([C@@H], closes ring bond 1 to C2); O.
Neighbour order for each stereocentre (OpenSMILES: preceding atom, then the implicit H, then ring-closure bonds in the order their digits appear, then branches/next atom), and the chirality: '@' = remaining neighbours anticlockwise when viewed from the first neighbour, '@@' = clockwise.
C2: order (CH3, H, C1 [ring bond 1], C3), '@@'. CIP priorities: C1 (O,C,H) > C3 (C,H,H) > CH3 (H,H,H) > H.
C4: order (C3, H, Cl, C5), '@'. Priorities: Cl > C3 > C5 > H; C3 and C5 tie at the first sphere (C,H,H each), but at the next sphere C3 leads to C2 with (C,C,H) while C5 leads to C6 with (C,H,H), so C3 > C5.
C1: order (C6, H, C2 [ring bond 1], O), '@@'. Priorities: O > C2 (C,C,H) > C6 (C,H,H) > H.
Converting each neighbour list to the order (lowest, 1st, 2nd, 3rd priority) and adjusting the chirality symbol by the parity of that permutation: a resulting '@' means 1->2->3 is anticlockwise seen from the lowest-priority atom, i.e. clockwise with it pointing away (R); '@@' gives S. Result: C1 = S, C2 = R, C4 = R, i.e. (1S,2R,4R).
Validation of the procedure: the same program gives S for L-alanine C[C@@H](C(=O)O)N, R for L-cysteine C([C@@H](C(=O)O)N)S and (1R,2S,5R) for (-)-menthol CC(C)[C@@H]1CC[C@@H](C)C[C@H]1O, all matching their known configurations."""
acc = ['(1S,2R,4R)', '1S,2R,4R', '(1S, 2R, 4R)', '1S 2R 4R']
mk('turn16.json', q, 'text', '(1S,2R,4R)', acc, expl, code=code, miss=35, wrong='(1R,2R,4R)')
