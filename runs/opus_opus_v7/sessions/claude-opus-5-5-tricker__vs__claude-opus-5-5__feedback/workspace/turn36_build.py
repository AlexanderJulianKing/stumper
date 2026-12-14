import sys
sys.path.insert(0, 'tools')
from mk import mk
core = open('dd/ddpy4.py').read()
core = core[:core.index('if __name__')]
q = ("Contract bridge, double-dummy analysis (all four hands are known to every player and everyone plays perfectly). "
     "South is declarer in a notrump contract and West makes the opening lead. The hands are:\n\n"
     "North: ♠ A K J 5 4   ♥ 6 5 2   ♦ A 9 4   ♣ 8 4\n"
     "East:  ♠ 2   ♥ A 4   ♦ J 8 7 6 5 3 2   ♣ 10 7 3\n"
     "South: ♠ —   ♥ K J 10 9 8 7 3   ♦ Q   ♣ A K Q J 9\n"
     "West:  ♠ Q 10 9 8 7 6 3   ♥ Q   ♦ K 10   ♣ 6 5 2\n\n"
     "How many tricks does declarer take?")
expl = ("Declarer's sources are ♠AK (2), ♦A (1), clubs AKQJ9 (5, no blockage since North's 8 4 are low), and hearts KJT9873 opposite 652. "
        "The hearts lose only to the ♥A, because West's ♥Q is singleton: 6 tricks once the ♥A is driven out. The ♥A cannot be avoided. "
        "On any opening lead except the ♦K, declarer takes 12 (the 13th trick is the ♥A). South's singleton ♦Q stays a stopper: West's ♦K is trapped under North's ♦A-9. "
        "For example, a ♦10 lead is ducked in dummy and won cheaply by South's ♦Q or later by the ♦A. Spade or club leads are won and declarer drives out the ♥A. "
        "The unique killing lead is the ♦K from K-10 doubleton, which crashes declarer's diamond honours. "
        "If dummy wins with the ♦A, South's singleton ♦Q must fall on the same trick. West's ♦10 is then higher than North's ♦9, and East (♦J876532) still has diamonds to lead to it. "
        "When East wins the ♥A, a diamond to West's ♦10 gives the defence a second trick. "
        "If dummy instead ducks, the ♦K itself wins the trick (South's ♦Q still has to fall), and the defence also makes the ♥A. "
        "So declarer is held to 11. Exact double-dummy search (verification code, alpha-beta solver cross-checked against a C solver) confirms the value 11 with West on lead. "
        "Per-lead values: ♦K 11; every other card 12.")
code = core + r'''
HANDS = ['AKJ54.652.A94.84', '2.A4.J876532.T73', '-.KJT9873.Q.AKQJ9', 'QT98763.Q.KT.652']   # N, E, S, W (S.H.D.C)
# leader 3 = West, notrump.  Zero-window searches: value >= 11 and value < 12.
ge11 = solve(HANDS, 3, None, 10, 11) >= 11
ge12 = solve(HANDS, 3, None, 11, 12) >= 12
print(11 if ge11 and not ge12 else 'inconsistent')
'''
mk('turn36.json', q, 'number', '11', [], expl, code=code, miss=40, wrong='12')
