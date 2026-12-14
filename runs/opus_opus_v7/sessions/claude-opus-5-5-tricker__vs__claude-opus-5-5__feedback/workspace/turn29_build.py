import sys; sys.path.insert(0,'tools')
from mk import mk
code = open('tools/fold.py').read().split('if __name__')[0] + """
n = fold({'A': (0,0), 'B': (0,1), 'C': (1,1), 'D': (1,2), 'E': (2,2), 'F': (2,3)}, 'C')
f = n['E']; u = n['A']
d = tuple(-x for x in f)
right = (d[1]*u[2] - d[2]*u[1], d[2]*u[0] - d[0]*u[2], d[0]*u[1] - d[1]*u[0])
print([k for k, v in n.items() if v == right][0])
"""
q = """Six squares form the net of a cube. Each square has a letter printed on one side, and the net is shown from the printed side (a dot is an empty space; squares that touch along an edge are joined):

A B . .
. C D .
. . E F

The net is folded into a cube so that all six letters are on the outside of the cube. You hold the cube so that the face with E is facing you and the face with A is on top. Which letter is on the face to your right?"""
expl = """Fold with the printed side outward, i.e. fold every flap away from the viewer of the net. Take C as the face toward you; then the squares attached to it go to the matching sides: B (above C in the net) becomes the top, D (right of C) the right face. A is attached to the left edge of B, so when B folds back to become the top, A folds down on the left: A is the left face. E is attached below D; when D folds back to become the right face, E folds under: E is the bottom. F, attached to the right of E, then becomes the back face (opposite C). So: front C, top B, left A, right D, bottom E, back F (opposite pairs C-F, B-E, A-D; all six distinct, so the net is valid).
Now turn the cube so that E faces you: tip it so the bottom comes to the front: front E, top C, back B, bottom F, left A, right D. Then rotate about the axis pointing at you so that A (left) goes to the top, which moves left->top->right->bottom: front E, top A, right C, bottom D, left F, back B. The face on your right is C.
(The mirror-image folding, i.e. letters inside, would give F.) The verification code folds the net in 3D with rotation matrices, folding each flap away from the printed side, and computes the right-hand face as (viewing direction) x (up)."""
mk('turn29.json', q, 'word', 'C', [], expl, code=code, miss=25, wrong='F')
