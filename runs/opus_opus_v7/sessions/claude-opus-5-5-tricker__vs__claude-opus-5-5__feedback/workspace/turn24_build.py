import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Compute a + b + c + d, where:

a = the number of stars on the official flag of the United States on 21 August 1959, the day Hawaii was admitted as a state;
b = the number of days in February 1918 in Soviet Russia's official calendar;
c = the number of states in the United States on 15 December 1791, the day the Bill of Rights was ratified;
d = the number of chemical elements that had IUPAC-approved names on 1 January 2016."""
expl = """a = 49. Under the Flag Act of 1818, a star for a new state is added on the 4th of July following its admission. Alaska (admitted 3 Jan 1959) gave the 49-star flag from 4 July 1959; Hawaii (admitted 21 Aug 1959) gave the 50-star flag only from 4 July 1960 (Executive Order 10834, signed 21 Aug 1959, prescribed the 50-star design effective 4 July 1960). So on 21 August 1959 the official flag had 49 stars.
b = 15. The Soviet decree adopting the Gregorian calendar made the day after 31 January 1918 be 14 February 1918, so February 1918 consisted of the 14th to the 28th: 15 days.
c = 14. Vermont was admitted as the 14th state on 4 March 1791 (Kentucky only on 1 June 1792); this is why Virginia's ratification on 15 December 1791 was the 11th of 14 states, the three-quarters needed.
d = 114. Elements 1-112 were named by then (copernicium, 112, in 2010), and flerovium (114) and livermorium (116) were named in May 2012. Elements 113, 115, 117 and 118 had their discoveries recognised on 30 December 2015, but their names (nihonium, moscovium, tennessine, oganesson) were approved only on 28 November 2016. So 112 + 2 = 114 named elements.
a + b + c + d = 49 + 15 + 14 + 114 = 192."""
code = "print(49 + 15 + 14 + 114)\n"
mk('turn24.json', q, 'number', '192', [], expl, code=code, miss=25, wrong='195')
