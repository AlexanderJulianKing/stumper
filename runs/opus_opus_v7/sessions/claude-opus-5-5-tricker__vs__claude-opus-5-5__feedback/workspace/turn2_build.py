import sys; sys.path.insert(0,'tools')
from mk import mk
q = """In Microsoft Excel for Windows, using the default 1900 date system, a cell contains the formula

=WEEKDAY(DATE(1900,1,1))

What number does the cell display?"""
expl = """DATE(1900,1,1) returns serial number 1 in the 1900 date system. WEEKDAY with the default return_type (1) gives 1 = Sunday ... 7 = Saturday, computed from the serial number as ((serial - 1) mod 7) + 1 (check: 1 January 2024, a Monday, is serial 45292; (45291 mod 7) + 1 = 2 = Monday, correct). For serial 1 this gives 1, i.e. Sunday.
Excel deliberately treats 1900 as a leap year (it has a fictitious 29 February 1900, serial 60, kept for Lotus 1-2-3 compatibility). Because of that extra day, every serial before 60 is labelled one weekday too late relative to the real calendar: the real 1 January 1900 was a Monday, but Excel reports Sunday. Microsoft's support article 'Excel incorrectly assumes that the year 1900 is a leap year' states that the WEEKDAY function returns incorrect values for dates before March 1, 1900. So the cell shows 1 (not 2)."""
code = """serial = 1  # DATE(1900,1,1) in Excel's 1900 system
# anchor: serial 45292 = 2024-01-01 (Monday, WEEKDAY=2); Excel's weekday is a pure function of the serial
anchor_serial, anchor_wd = 45292, 2
print((anchor_wd - 1 + (serial - anchor_serial)) % 7 + 1)
"""
mk('turn2.json', q, 'number', '1', [], expl, code=code, miss=40, wrong='2')
