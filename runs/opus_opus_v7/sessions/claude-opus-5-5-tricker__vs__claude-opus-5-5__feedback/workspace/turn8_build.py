import sys; sys.path.insert(0,'tools')
from mk import mk
q = """No-limit Texas hold'em tournament, played under the Poker TDA rules. On the flop, with four players still in the hand and no bets yet on this street, the action goes:

- Player A bets 100.
- Player B goes all-in for 130 (his whole stack).
- Player C goes all-in for 210 (her whole stack).
- Player D, who has plenty of chips, now wants to raise.

What is the smallest total amount D can make it (i.e. the minimum size of D's raise, stated as his total bet on this street)?"""
expl = """Under Poker TDA rules (Rule 'Raise Amounts'), in no-limit a raise must be at least the size of the largest previous bet or raise of the current betting round. On this street the bets/raises were: A's opening bet of 100; B's all-in to 130 (an increase of only 30, an incomplete raise); C's all-in to 210 (an increase of 80 over 130, also less than a full raise). The largest previous bet or raise is A's 100. So D must make it at least 210 + 100 = 310. (Short all-ins do not reduce the minimum raise increment; the TDA illustration addendum gives the same pattern: blinds 50-100, A raises to 300, B all-in for 450 total, C's minimum raise is to 650 = 450 + 200.) Tempting wrong answers: 290 (adding C's 80), 320 (adding the cumulative 110), 420 (doubling)."""
code = "bets=[100,130,210]\nincs=[bets[0]]+[b-a for a,b in zip(bets,bets[1:])]\nprint(bets[-1]+max(incs))\n"
mk('turn8.json', q, 'number', '310', [], expl, code=code, miss=30, wrong='290')
