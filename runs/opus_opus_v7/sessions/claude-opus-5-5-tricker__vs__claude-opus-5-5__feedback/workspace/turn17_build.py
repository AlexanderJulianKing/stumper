import sys; sys.path.insert(0,'tools')
from mk import mk
q = """In MySQL 8.0 with default settings (character set utf8mb4 and the default collation for the connection), what value does this query return?

SELECT ('abc' = 'ABC') + ('abc' = 'abc ') + ('abc' = 'ábc');"""
expl = """In MySQL 8.0 the default collation for utf8mb4 (and so the default collation_connection that string literals get) is utf8mb4_0900_ai_ci: accent-insensitive (ai), case-insensitive (ci), based on UCA 9.0.0. All the _0900_ collations have the pad attribute NO PAD (MySQL Reference Manual, 'Unicode Character Sets' / 'Trailing Space Handling in Comparisons'; INFORMATION_SCHEMA.COLLATIONS shows PAD_ATTRIBUTE = 'NO PAD' for utf8mb4_0900_ai_ci). With NO PAD, trailing spaces are significant in comparisons, unlike the older PAD SPACE collations such as utf8mb4_general_ci.
So: 'abc' = 'ABC' -> 1 (case-insensitive); 'abc' = 'abc ' -> 0 (the trailing space counts under NO PAD); 'abc' = 'ábc' -> 1 (accent-insensitive). Comparison results are integers 1/0, so the sum is 1 + 0 + 1 = 2.
(Under MySQL 5.7's default utf8mb4_general_ci, a PAD SPACE collation, the middle comparison would be 1 and the total 3.)"""
code = "case_insensitive = 1\nno_pad_trailing_space_equal = 0\naccent_insensitive = 1\nprint(case_insensitive + no_pad_trailing_space_equal + accent_insensitive)\n"
mk('turn17.json', q, 'number', '2', [], expl, code=code, miss=40, wrong='3')
