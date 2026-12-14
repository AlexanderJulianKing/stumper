import sys; sys.path.insert(0,'tools')
from mk import mk
code = open('tools/hebrew.py').read().split('if __name__')[0] + """
d = gdate(new_year(5688))
print('%d %s %d' % (d.day, d.strftime('%B'), d.year))
"""
q = """In the fixed (rabbinic) Hebrew calendar, Rosh Hashanah is 1 Tishrei. On which date of the Gregorian calendar did 1 Tishrei of the Hebrew year 5688 fall? (Give the civil date of the daytime of 1 Tishrei; the Hebrew day itself begins at nightfall the evening before.)"""
expl = """The fixed calendar sets 1 Tishrei from the molad (mean conjunction) of Tishrei with the four postponement rules (dehiyyot): (1) lo ADU rosh - never on Sunday, Wednesday or Friday; (2) molad zaken - if the molad is at or after noon, postpone a day; (3) GaTaRaD - in a common year, if the molad falls on Tuesday at or after 9 h 204 parts (3:11:20 am), postpone; (4) BeTUTeKaPoT - if the year following a leap year has its molad on Monday at or after 15 h 589 parts (9:32:43 1/3 am), postpone to Tuesday.
For 5688: 5687 was a leap year (year 11 of the 19-year cycle), and the molad of Tishrei 5688 falls on a Monday after 15 h 589 parts (after 9:32 am), but before noon, so neither molad zaken nor lo ADU applies to Monday, but BeTUTeKaPoT does: Rosh Hashanah is postponed from Monday to Tuesday. (Without this rule the year 5687 would have had 382 days, an impossible length.) Tuesday 1 Tishrei 5688 = Tuesday 27 September 1927.
Two independent implementations agree: the Calendrical Calculations formula (hebrew-calendar-elapsed-days with the year-length correction; verification code) and a direct molad + four-dehiyyot computation; both reproduce every Rosh Hashanah 5770-5784 (e.g. 4 Oct 2005 for 5766, 16 Sep 2023 for 5784) and agree with each other for all years 3800-8999. The tempting wrong answer from omitting BeTUTeKaPoT is Monday 26 September 1927."""
acc = ['27 September 1927', '1927-09-27', 'September 27, 1927', 'Tuesday 27 September 1927', '27/09/1927', 'Tuesday, September 27, 1927']
mk('turn27.json', q, 'text', '27 September 1927', acc, expl, code=code, miss=30, wrong='26 September 1927')
