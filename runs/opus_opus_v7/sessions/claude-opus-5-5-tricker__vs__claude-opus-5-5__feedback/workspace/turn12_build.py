import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Baseball, Official Baseball Rules (MLB). Top of the 5th inning, one out, runners on second and third.

The batter hits a fly ball to right field, and the right fielder catches it (two outs). The runner on third leaves third base before the ball is caught and then runs home, touching home plate after the catch. The runner on second waits, tags up properly after the catch, and tries to advance to third, but he is tagged out before reaching third base (three outs). That tag is made after the runner from third has touched home plate.

Before any infielder or the pitcher has left fair territory, the defence properly appeals at third base that the runner from third left too early, and the umpire upholds the appeal.

How many runs score for the batting team on this play?"""
expl = """Without the appeal, the run would count: the third out (runner from second tagged out at third) is not a force out, and the runner from third touched home before it (a 'time play', OBR 5.08(a)).
But the runner from third left his base before the fly ball was caught; under OBR 5.09(c)(1) he is out on appeal if the defence tags his original base (third) before he returns. An appeal may still be made after the third out of the half-inning, as long as it is made before all infielders and the pitcher have left fair territory (OBR 5.09(c)). The Comment to 5.09(c) says appeal plays may require the umpire to recognise an apparent 'fourth out': if the third out is made during a play in which an appeal play is sustained on another runner, the appeal play decision takes precedence in determining the out. The upheld appeal makes the runner from third out, so his run is nullified (a runner who is put out does not score). Hence 0 runs score on the play.
(The tempting answer 1 treats the inning as over after the tag at third and ignores the 'fourth out' appeal.)"""
code = "run_before_third_out = 1\nappeal_upheld_on_scoring_runner = True\nprint(0 if appeal_upheld_on_scoring_runner else run_before_third_out)\n"
mk('turn12.json', q, 'number', '0', [], expl, code=code, miss=30, wrong='1')
