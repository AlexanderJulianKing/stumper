import sys; sys.path.insert(0,'tools')
from mk import mk
dd = open('dd/ddpy.py').read().split('if __name__')[0]
code = dd + """
print(solve(['A32.AKJ.A432.432', 'T98.Q987.QJT9.T9', 'KQJ.432.K5.AKQJ5', '7654.T65.876.876'], 3, None))
"""
q = """Contract bridge, double-dummy analysis (all four hands are known to every player and everyone plays perfectly). South is declarer in a notrump contract and West makes the opening lead. The hands are:

North: ♠ A 3 2   ♥ A K J   ♦ A 4 3 2   ♣ 4 3 2
East:  ♠ 10 9 8   ♥ Q 9 8 7   ♦ Q J 10 9   ♣ 10 9
South: ♠ K Q J   ♥ 4 3 2   ♦ K 5   ♣ A K Q J 5
West:  ♠ 7 6 5 4   ♥ 10 6 5   ♦ 8 7 6   ♣ 8 7 6

How many tricks does declarer take?"""
expl = """Sure tricks: spades A, K, Q (3; both North and South hold three spades), hearts A, K (2), diamonds A, K (2), clubs A, K, Q, J, 5 (5; the defenders' five clubs fall in three rounds) = 12.
A 13th trick could only come from the heart jack or North's fourth diamond, and East alone guards both: East has Q-9-8-7 of hearts behind North's A-K-J (so the heart finesse loses and the jack wins only if East's queen falls or is discarded) and Q-J-10-9 of diamonds, which stops North's long diamonds. Both threats (the heart jack and the long diamond) are in North, which plays BEFORE East whenever South leads (order South, West, North, East); so on the long clubs and spades North must discard first and East simply keeps the guard in whichever red suit North still threatens. When North leads, East discards before South, but South holds no threat cards. So this squeeze is positionally invalid and fails, and there is no other way to a 13th trick: the double-dummy result is 12. (If the East and West hands were exchanged, West would be squeezed and declarer would make 13 — that version is the tempting misreading.)
The verification code is an exhaustive double-dummy solver (alpha-beta with transposition table; cross-checked against brute force on random small endings) and returns 12 for this deal with West on lead."""
mk('turn21.json', q, 'number', '12', [], expl, code=code, miss=30, wrong='13')
