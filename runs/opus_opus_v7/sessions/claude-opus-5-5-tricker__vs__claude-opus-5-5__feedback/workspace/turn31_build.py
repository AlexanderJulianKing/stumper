import sys; sys.path.insert(0,'tools')
from mk import mk
q = """Priya fills a completely transparent, clear plastic bag with red grapes, seals it, and sticks a large printed label on it that says "GREEN APPLES". The label covers only a small corner of the bag, so the grapes are plainly visible through the rest of it. She hands the bag to her friend Tomás, who has normal eyesight, can read English, and has never seen the bag before. Tomás looks at the bag and reads the label.

What fruit does Tomás now believe is in the bag?"""
expl = """The bag is transparent and the grapes are plainly visible to Tomás, who has normal eyesight and looks at the bag. Direct perception of the contents overrides the misleading label, so he believes it contains (red) grapes, and at most that the label is wrong. This is the 'transparent container' control in false-belief (unexpected-contents) tests: unlike the opaque-box version, where a reader of the label would believe the label, here the true contents are seen, so the belief matches reality: grapes."""
code = "print('grapes')\n"
mk('turn31.json', q, 'word', 'grapes', ['red grapes', 'grape', 'Grapes'], expl, code=code, miss=10, wrong='green apples')
