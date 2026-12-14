import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Skat, played under the International Skat Order (ISkO). The declarer won the bidding with a bid of 48 and, after picking up the Skat, announced a Diamonds suit game (not a Hand game, no Schneider or Schwarz announced, not ouvert).

At the end of play it turns out that the declarer's cards, together with the Skat, included the Jack of Clubs but not the Jack of Spades. The declarer took 75 card points (the defenders took 45).

What score is entered for the declarer for this game (state it as a positive or negative number, ignoring any tournament bonus points such as the Seeger-Fabian 50/40 points)?"""
expl = """Base value of Diamonds = 9. Matadors: the declarer (with the Skat) holds the Club Jack but not the Spade Jack, so the game is played 'with 1'. Multiplier = 1 (matadors) + 1 (game) = 2; 75 card points is a simple win (no Schneider, since the defenders took more than 30). Game value = 9 × 2 = 18.
The bid was 48 > 18, so the declarer has overbid ('überreizt'). Under ISkO an overbid game is lost regardless of the card points, and its value is the lowest multiple of the base value of the declared game that is at least the bid: the lowest multiple of 9 that is ≥ 48 is 54. A lost game that is not a Hand game is scored at double the (negative) game value: −2 × 54 = −108.
Tempting wrong answers: −96 (doubling the bid), −36 (doubling 18), +18 (ignoring the overbid), −54 (forgetting the doubling)."""
code = """import math
base = 9; matadors = 1; bid = 48
value = base * (matadors + 1)
if value < bid:
    lost_value = math.ceil(bid / base) * base
    print(-2 * lost_value)
else:
    print(value)
"""
mk('turn14.json', q, 'number', '-108', ['−108'], expl, code=code, miss=40, wrong='-96')
