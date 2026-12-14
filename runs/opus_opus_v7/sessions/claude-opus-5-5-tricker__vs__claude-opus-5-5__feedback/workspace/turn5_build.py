import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Japanese riichi mahjong, standard modern rules. It is the East round and you are the West seat (not the dealer). There are no honba (counter sticks), and your hand contains no dora of any kind (no dora, ura-dora, kan-dora or red fives).

Earlier in the hand you declared a concealed kan (ankan) of Green Dragons. You then declared riichi with this closed hand:

  Concealed kan: Green Dragon ×4
  Concealed tiles: 1m 1m 1m, 3p 4p 5p, 6p 6p, West West

(m = characters/man, p = circles/pin.) Two turns later, with no calls made by anyone in between, the player on your left discards a 6p and you win on it by ron.

How many points does the discarder pay you for this hand?"""
expl = """Final hand: [Green ×4 concealed kan] [1m1m1m] [3p4p5p] [6p6p6p] + pair West-West. The wait was a shanpon (6p or West); the hand has no other decomposition.
Yaku: riichi 1 han; Green Dragon set (yakuhai) 1 han. Not ippatsu (two turns passed, no interruption needed to rule it out: ippatsu requires winning within one go-around of the riichi discard). No sanankou: a triplet completed by ron on a shanpon wait counts as an open (minkou) triplet, so only two concealed sets (the Green ankan and 1m1m1m) exist. No tanyao, chanta, toitoi or honitsu. Total 2 han.
Fu: base 20; closed-hand ron (menzen kafu) +10; concealed kan of honours +32; concealed triplet of terminals (1m) +8; 6p triplet completed by ron = open triplet of simples +2; pair of seat wind (West for the West seat) +2; shanpon wait +0. Sum 74, rounded up to 80 fu.
Basic points = 80 × 2^(2+2) = 1280 (below the mangan cap of 2000). Non-dealer ron pays 4 × 1280 = 5120, rounded up to the next 100 = 5200.
(The common mistake of treating the 6p triplet as concealed would add sanankou for 4 han 80 fu = mangan 8000.)"""
code = """import math
fu = 20 + 10 + 32 + 8 + 2 + 2
fu = math.ceil(fu / 10) * 10
han = 2
basic = min(fu * 2 ** (2 + han), 2000)
print(math.ceil(4 * basic / 100) * 100)
"""
mk('turn5.json', q, 'number', '5200', [], expl, code=code, miss=35, wrong='8000')
