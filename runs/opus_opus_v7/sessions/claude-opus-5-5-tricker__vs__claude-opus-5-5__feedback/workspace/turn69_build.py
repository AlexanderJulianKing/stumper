import sys
sys.path.insert(0, 'tools')
from mk import mk
q = ("Stroke play under the Rules of Golf (2023 edition), with no Local Rules in effect. On a par-4 hole, Mia's play goes as follows:\n"
     "1. Her tee shot comes to rest out of bounds. She plays again from the teeing area under stroke and distance.\n"
     "2. That ball comes to rest in a red penalty area. She takes lateral relief and drops a ball, which comes to rest in the relief area.\n"
     "3. Her next shot strikes a tree, rebounds and accidentally hits Mia herself, then comes to rest in the fairway.\n"
     "4. From the fairway she makes a stroke during which the clubhead accidentally strikes the ball twice in one swing; the ball comes to rest on the putting green.\n"
     "5. While marking and lifting her ball on the green she accidentally drops her coin-marker onto the ball, moving it; she replaces the ball.\n"
     "6. She putts with the flagstick attended-free and left in the hole; the ball strikes the flagstick and comes to rest in the hole.\n\n"
     "What is Mia's score for the hole?")
ans = "7"
expl = ("Strokes: tee shot (1). Out of bounds: stroke-and-distance penalty (2). Second tee shot (3). "
        "Lateral relief from the red penalty area: one penalty stroke (4). Shot that rebounds off the tree and hits Mia (5): "
        "since 2019, Rule 11.1a gives no penalty when a ball in motion accidentally hits the player. "
        "Double hit (6): Rule 10.1a counts only one stroke and no penalty. "
        "Accidentally moving the ball on the putting green: no penalty under Rule 13.1d; it is replaced. "
        "The holing putt (7): since 2019 a ball played from the green may hit an unattended flagstick left in the hole without penalty (Rule 13.2a), "
        "and it is holed. Score: 7.")
code = r'''strokes = 0
strokes += 1   # tee shot (out of bounds)
strokes += 1   # stroke-and-distance penalty
strokes += 1   # replayed tee shot (into red penalty area)
strokes += 1   # lateral relief penalty
strokes += 1   # shot hitting tree and player: no penalty (Rule 11.1a)
strokes += 1   # double hit counts as one stroke, no penalty (Rule 10.1a)
strokes += 0   # accidental movement on putting green: no penalty (Rule 13.1d)
strokes += 1   # putt hitting flagstick in hole: no penalty (Rule 13.2a), holed
print(strokes)
'''
mk('turn69.json', q, 'number', ans, [], expl, code=code, miss=5, wrong='9')
