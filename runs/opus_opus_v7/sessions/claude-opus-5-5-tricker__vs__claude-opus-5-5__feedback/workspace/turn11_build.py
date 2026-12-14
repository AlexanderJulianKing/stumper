import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Magic: The Gathering, current Comprehensive Rules. You control exactly these permanents, and no other effects are in play anywhere:

- three basic Islands and one basic Forest;
- one Saproling token (a 1/1 green Saproling creature token with no abilities);
- Life and Limb (enchantment): "All Forests and all Saprolings are 1/1 green Saproling creatures and Forest lands in addition to their other types.";
- Prismatic Omen (enchantment): "Lands you control are every basic land type in addition to their other types.";
- Glorious Anthem (enchantment): "Creatures you control get +1/+1."

The permanents entered the battlefield in this order: the lands and the Saproling token first, then Life and Limb, then Prismatic Omen, then Glorious Anthem.

What is the total power of all creatures you control?"""
expl = """Both Life and Limb (L&L) and Prismatic Omen have type-changing effects in layer 4 (L&L also sets colour in layer 5 and base P/T 1/1 in layer 7b).
Dependency check (CR 613.8a): L&L depends on Omen, because applying Omen would turn the Islands into Forests and so change what L&L applies to. Omen depends on L&L, because applying L&L would turn the Saproling token into a land (a 'Forest land in addition to its other types') and so change what Omen ('lands you control') applies to. This is a dependency loop, so by CR 613.8b the dependency rule is ignored for these effects and they apply in timestamp order: L&L (earlier) first, then Omen.
Layer 4: L&L applies to the objects that are Forests or Saprolings at that moment: the basic Forest and the Saproling token. Both become Saproling creatures and Forest lands. Then Omen gives every land you control (3 Islands, the Forest, the token) every basic land type; the Islands become Forests too, but L&L has already been applied, and per CR 613.6 L&L keeps applying in later layers to the same set of objects (the Forest and the token) only. So the Islands are not creatures.
Layer 7b: the Forest and the token have base P/T 1/1. Layer 7c: Glorious Anthem gives +1/+1, so each is 2/2.
Creatures you control: the Forest (2/2) and the Saproling token (2/2). Total power = 4.
(If one wrongly applies Omen first because L&L depends on it, ignoring the loop, all five lands/tokens become 2/2 creatures for total power 10.)"""
code = """islands, forests, tokens = 3, 1, 1
# dependency loop -> timestamp order: Life and Limb (earlier) applies to current Forests and Saprolings only
creatures = forests + tokens
print(creatures * (1 + 1))   # base 1 (layer 7b) + 1 from Glorious Anthem
"""
mk('turn11.json', q, 'number', '4', [], expl, code=code, miss=40, wrong='10')
