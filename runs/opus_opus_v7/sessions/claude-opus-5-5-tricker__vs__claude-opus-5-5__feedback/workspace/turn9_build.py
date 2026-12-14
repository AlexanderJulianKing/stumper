import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Daria has a 3-minute sand timer (an hourglass that takes exactly 3 minutes to empty), with all of its sand in the top bulb. At 14:00:00 she stands it upright on her desk. At 14:01:00 she gently lays it down on its side on the desk and leaves it there. At 14:02:30 she picks it up and stands it upright again, but turned over, so that the bulb that was on top at 14:00:00 is now at the bottom. The sand runs at a constant rate.

At what time does the last of the sand finish running through? Give the time as hh:mm:ss."""
expl = """14:00:00–14:01:00: upright, 1 minute's worth of sand runs from the original top bulb (call it A) into bulb B. A now holds 2 minutes' worth, B holds 1 minute's worth.
14:01:00–14:02:30: the timer lies on its side; with the neck horizontal no sand runs (this is the standard way to pause an hourglass). Still A = 2 min, B = 1 min.
14:02:30: stood upright turned over, so B is now on top with 1 minute's worth of sand, A at the bottom. That 1 minute's worth runs out at 14:03:30.
(The tempting answer 14:05:00 wrongly assumes the sand kept running while the timer lay on its side: then at 14:02:30 bulb B would hold 2.5 minutes' worth and would empty at 14:05:00.)"""
code = """top_A = 180; flowed = 60          # seconds of sand moved A->B before 14:01:00
B = flowed                           # no flow while on its side (14:01:00-14:02:30)
t = 14*3600 + 2*60 + 30 + B          # after flipping, B is on top and empties
print('%02d:%02d:%02d' % (t//3600, t%3600//60, t%60))
"""
mk('turn9.json', q, 'text', '14:03:30', ['14:03:30.', '2:03:30 pm', '14.03.30'], expl, code=code, miss=35, wrong='14:05:00')
