import sys; sys.path.insert(0,'tools')
from mk import mk
code = open('tools/cardsim2.py').read().split('if __name__')[0] + """
w, scores, turns = simulate()
print(sum(scores))
"""
q = """A deterministic card game. Follow the rules exactly.

Cards: 40 cards, numbered 1 to 10 in each of four colours R, G, B, Y. List them as R1, R2, ..., R10, G1, ..., G10, B1, ..., B10, Y1, ..., Y10 and number this list k = 0, 1, ..., 39 (so R1 is k = 0 and Y10 is k = 39). The deck is stacked so that the card with list number k is at position (11k + 36) mod 40, where position 0 is the top of the deck.

Deal: four players P1, P2, P3, P4. Deal one card at a time from the top of the deck, to P1, P2, P3, P4, P1, P2, ... until each player has 7 cards. Then turn the next top card face up to start the discard pile; this first card has no special effect, and the current colour is its colour. P1 takes the first turn, and play initially goes P1 → P2 → P3 → P4 → P1 → ...

A card is playable if it is a 1, or it has the current colour, or it has the same number as the top card of the discard pile.

On each turn the player acts as follows:
(a) If they hold a card that is not a 1 and has the same number as the top discard, they play it (if several, the one whose colour comes first in the order R, G, B, Y).
(b) Otherwise, if they hold a card that is not a 1 and has the current colour, they play the highest-numbered such card.
(c) Otherwise, if they hold a 1, they play it (if several, the one whose colour comes first in the order R, G, B, Y).
(d) Otherwise they draw the top card of the deck. If it is playable, they play it at once; if not, their turn ends.

After a card is played it becomes the top discard and the current colour becomes its colour, except for a 1: after playing a 1, the player names as the current colour the colour of which they now hold the most cards that are not 1s (ties broken by the order R, G, B, Y; if they hold no such cards, R).

Effects of the card just played: a 10 reverses the direction of play; a 7 makes the next player in the direction of play miss their turn; a 2 makes the next player draw two cards (one at a time) and miss their turn. Other cards have no effect. If a player plays their last card, the game ends immediately and that card's effect is not carried out.

Whenever a card has to be drawn and the deck is empty, all cards of the discard pile except its top card become the new deck, in the order in which they were played (the earliest-played card becomes the top of the new deck); the top card stays as the discard pile. If there is still no card to draw, no card is drawn.

When the game ends, each player scores penalty points equal to the total of the numbers on the cards left in their hand, except that each 1 left in hand counts 20.

What is the total number of penalty points scored by all four players together?"""
expl = """Direct simulation of the stated rules (verification code). The stacked deck from the top begins 5R 6G 7B 8Y 9R 10G 1Y 2R 3G 4B 5Y 6R 7G 8B 9Y 10R 1B 2Y 3R 4G 5B 6Y 7R 8G 9B 10Y 1G 2B; P1..P4 are dealt cards 0..27 in rotation and the first discard is 3Y (position 28). Play lasts 81 turns; the discard pile is recycled into the deck twice (25 cards, then 30 cards); P3 plays out first. The penalties left in hand are P1 17, P2 19, P3 0, P4 12, total 48. Opening of the game for checking: P1 3G (same number as 3Y), P2 10G (reverses), P1 7G (skips P4), P3 7R, P1 9R, P4 10R (reverses), P1 5R, P2 4R, P3 3R, P4 6R, P1 1B (declares B), P2 8B, P3 7B (skips P4), P1 9B, P2 4B, P3 1G, P4 8Y, P1 draws and passes, ..."""
mk('turn32.json', q, 'number', '48', [], expl, code=code, miss=20, wrong=None)
