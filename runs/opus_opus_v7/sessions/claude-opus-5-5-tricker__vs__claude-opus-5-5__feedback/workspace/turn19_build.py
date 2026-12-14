import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Magic: The Gathering, current Comprehensive Rules. Two players, A and B; it is A's turn. Player B is at 20 life.

Player A controls:
- Creature X: a 3/3 with double strike, trample and lifelink;
- Creature Y: a 3/3 with deathtouch and trample;
- Furnace of Rath (enchantment): "If a source would deal damage to a permanent or player, it deals double that damage to that permanent or player instead."

Player B controls:
- Creature P: a 2/4 with no abilities;
- Creature W: a 1/5 with no abilities;
- Blood Artist (creature, 0/1): "Whenever Blood Artist or another creature dies, target player loses 1 life and you gain 1 life."

At the start of combat, B cast Healing Salve choosing the mode "Prevent the next 3 damage that would be dealt to any target this turn", targeting B. A attacks B with X and Y. B blocks X with P and Y with W; Blood Artist does not block. No other spells or abilities are used and no other effects exist.

Player A always assigns combat damage so as to deal as much damage to B as possible. Player B makes every choice available to them so as to end with as much life as possible.

After combat damage has been dealt and every resulting triggered ability has resolved, what is player B's life total?"""
expl = """First-strike combat damage step: only X (double strike) deals damage. X has trample, so it must assign lethal damage to its blocker P before any to B. Lethal damage is judged from toughness and marked damage only, 'but not any abilities or effects that might change the amount of damage that's actually dealt' (CR 702.19c), so Furnace of Rath is ignored: lethal for P is 4, and X's 3 damage all goes to P (doubled by Furnace to 6). P dies (state-based action); Blood Artist triggers and B gains 1 (and targets A to lose 1): B = 21.
Regular combat damage step: X's blocker has been removed from combat, so X (trample) assigns all 3 of its damage to B (CR 702.19e). Y has deathtouch, so 1 damage to W counts as lethal (CR 702.2c): Y assigns 1 to W and 2 to B. So 5 damage is about to be dealt to B at the same time, subject to both the prevention shield (next 3 damage) and Furnace of Rath's doubling. B, as the affected player, chooses the order in which these effects apply (CR 616.1) and which damage the shield prevents (CR 615.7). Best for B: apply the prevention first to the undoubled damage, preventing 3 of the 5, then Furnace doubles the remaining 2, so B takes 4 (applying doubling first would give 10 - 3 = 7). B = 21 - 4 = 17. W, dealt deathtouch damage, dies; Blood Artist triggers again: B = 18.
No other creature dies (Y takes 2 from W after doubling, survives as a 3/3; X takes no damage; Blood Artist is not in combat). Lifelink only changes A's life. Final: B has 18 life."""
code = """life = 20
# first strike step: X's 3 damage all to P (lethal 4 ignores Furnace); P dies -> Blood Artist +1
life += 1
# regular step: X 3 (trample, blocker gone) + Y 2 (deathtouch: 1 to W) to B; prevent 3 first, then double
to_B = 3 + 2
life -= 2 * max(0, to_B - 3)
# W dies -> Blood Artist +1
life += 1
print(life)
"""
mk('turn19.json', q, 'number', '18', [], expl, code=code, miss=40, wrong='15')
