import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Solve this cryptic crossword clue (the number in brackets is the length of the answer):

Calming direction before grammatical case (8)"""
expl = """Definition: 'Calming' (adjective) = SEDATIVE.
Wordplay: 'direction' = SE (south-east, a compass direction), placed 'before' 'grammatical case' = DATIVE (the case of the indirect object): SE + DATIVE = SEDATIVE (8 letters).
Check: S-E-D-A-T-I-V-E; 'sedative' means 'tending to calm or soothe' (Collins, Merriam-Webster). No other 8-letter word meaning 'calming' is a direction followed by a grammatical case (e.g. SOOTHING, PLACATORY and RELAXING do not parse)."""
code = "print('SE' + 'DATIVE')\n"
mk('turn28.json', q, 'word', 'SEDATIVE', ['sedative'], expl, code=code, miss=20, wrong='SOOTHING')
