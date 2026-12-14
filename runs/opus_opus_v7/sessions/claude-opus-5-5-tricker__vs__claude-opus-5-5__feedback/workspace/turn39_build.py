import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("Four-player French Tarot, scored by the official rules of the Fédération Française de Tarot (FFT).\n\n"
     "The taker bids Garde Sans. During play the taker shows a double poignée (handful). "
     "At the end of the deal, the cards belonging to the taker (the tricks the taker won plus the chien) contain exactly one oudler and are worth 48 card points. "
     "The last trick was won by the taker, and the taker won it with the Petit (the 1 of trumps). No chelem was announced or made.\n\n"
     "What number is written for the taker on the score sheet for this deal? (The four players' scores for the deal sum to zero; give a signed whole number.)")
expl = ("With one oudler the taker needs 51 points and made 48, so the contract fails by 3. "
        "The contract is worth 25 points plus the 3-point difference, giving 28, times the Garde Sans coefficient 4: 112 to the defence. "
        "Petit au bout goes to whichever side takes it, whatever the contract's result, and is 10 × the coefficient. The taker took it, so 40 to the taker. "
        "The poignée bonus is not multiplied and goes to the side that wins the deal, not to the side that showed it. The defence won the deal, so the double poignée's 30 goes to the defence. "
        "Net per defender: 112 - 40 + 30 = 102, i.e. ((25 + 3 - 10) × 4) + 30 = 102. "
        "In four-player tarot the taker settles with each of the three defenders, so the taker scores -3 × 102 = -306 and each defender +102.")
code = r'''needed = {0: 56, 1: 51, 2: 41, 3: 36}
coef = {'petite': 1, 'garde': 2, 'garde sans': 4, 'garde contre': 6}
oudlers, points, contract = 1, 48, 'garde sans'
diff = points - needed[oudlers]                 # -3
won = diff >= 0
c = coef[contract]
taker_per_defender = (25 + abs(diff)) * c * (1 if won else -1)
taker_per_defender += 10 * c                    # petit au bout won by the taker's side
poignee = 30                                    # double poignee, unmultiplied, to the winners of the deal
taker_per_defender += poignee if won else -poignee
print(3 * taker_per_defender)                   # taker's column in 4-player tarot
'''
mk('turn39.json', q, 'number', '-306', [], expl, code=code, miss=30, wrong='-126')
