import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("Shogi (standard rules). Position in SFEN: 8k/L8/2N1r2G1/5P3/3B5/9/9/4S4/4K4 b GLNP 1\n\n"
     "In words: Gote (White) has only a king on 1a and a rook on 5c. "
     "Sente (Black, to move) has a king on 5i, a silver on 5h, a bishop on 6e, an unpromoted pawn on 4d, a gold on 2c, a knight on 7c and a lance on 9b. "
     "Sente also holds one gold, one lance, one knight and one pawn in hand. "
     "(Files are numbered 1–9 from Sente's right; ranks a–i from Gote's side.)\n\n"
     "How many legal moves does Sente have? Count each drop and each board move separately; a move that may either promote or not counts as two moves.")
ans = "281"
expl = ("Board moves (33). King: 4h, 4i, 6h, 6i (4). The silver on 5h is pinned on the 5-file by the rook on 5c, so only 5g (1). "
        "Gold on 2c: 1b, 1c, 2b, 2d, 3b, 3c (6). Lance 9b–9a, which must promote (1). Knight 7c to 6a or 8a, which must promote (2). Pawn 4d–4c, with or without promotion (2). "
        "Bishop on 6e: 2a, 3b, 4c and 8c, each with or without promotion (8), plus 5d, 7d, 5f, 4g, 3h, 2i, 7f, 8g, 9h (9), for 17. "
        "Drops (248), with 72 empty squares. Gold: 72. Lance: not on rank a, so 64. Knight: not on ranks a–b, so 56. "
        "Pawn: not on rank a (leaving 64), not on the 4-file because a Sente pawn is already there (nifu: 64 − 7 = 57), "
        "and not on 1b: P*1b would be checkmate by pawn drop (uchifuzume), which is illegal. "
        "The king on 1a cannot take the pawn because the gold on 2c guards it, 2b is guarded by the gold, 2a is covered by the bishop along 6e–5d–4c–3b–2a, "
        "and nothing else can capture or block. So pawn drops: 56. Total 33 + 72 + 64 + 56 + 56 = 281.")
src = open('tools/shogi.py').read()
core = src[:src.index('if __name__')]
core = core.replace("class Pos:\n    def __init__(self):\n        self.bd = {}; self.hand = {'b': {}, 'w': {}}; self.turn = 'b'\n    def copy(self):\n        p = Pos(); p.bd = dict(self.bd); p.hand = {'b': dict(self.hand['b']), 'w': dict(self.hand['w'])}; p.turn = self.turn\n        return p\n    def key(self):\n        return (tuple(sorted(self.bd.items())), tuple(sorted(self.hand['b'].items())), tuple(sorted(self.hand['w'].items())), self.turn)\n",
"from dataclasses import dataclass, field\n@dataclass\nclass Pos:\n    bd: dict = field(default_factory=dict)\n    hand: dict = field(default_factory=lambda: {'b': {}, 'w': {}})\n    turn: str = 'b'\n    def copy(self):\n        return Pos(dict(self.bd), {'b': dict(self.hand['b']), 'w': dict(self.hand['w'])}, self.turn)\n")
code = core + '''
p = Pos()
p.bd[(1, 1)] = 'k'; p.bd[(5, 3)] = 'r'
p.bd[(2, 3)] = 'G'; p.bd[(6, 5)] = 'B'; p.bd[(5, 8)] = 'S'; p.bd[(5, 9)] = 'K'
p.bd[(7, 3)] = 'N'; p.bd[(9, 2)] = 'L'; p.bd[(4, 4)] = 'P'
p.hand['b'] = {'P': 1, 'N': 1, 'L': 1, 'G': 1}
p.turn = 'b'
print(len(legal(p)))
'''
mk('turn68.json', q, 'number', ans, [], expl, code=code, miss=10, wrong='282')
