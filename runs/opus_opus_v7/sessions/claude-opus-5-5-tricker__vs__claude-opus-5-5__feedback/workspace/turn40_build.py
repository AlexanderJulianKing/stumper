import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = open('rb/prog40.rb').read()
q = ("What does the following program print when it is run with Ruby 3.3 (CRuby/MRI)?\n\n```ruby\n" + prog + "```")
expl = ("Four behaviours changed in Ruby 3.x. "
        "(1) Since Ruby 3.2 (Feature #16806), a Struct class without keyword_init can also be initialized with keyword arguments when only keywords are passed. "
        "So Point.new(x: 3, y: 4) sets x = 3 and y = 4, and pt.x is 3. (Up to 3.1, x would be the whole hash {:x=>3, :y=>4}.) "
        "(2) Since Ruby 3.2 (Bug #16908), Hash#shift on an empty hash always returns nil instead of the default value, so first is nil (previously 0). "
        "(3) Since Ruby 3.0 (Feature #15504), all Range objects are frozen, so r.frozen? is true. "
        "(4) Since Ruby 3.0 (Bug #6087), Array#flatten (and drop, take, uniq, slice, * and others) called on an Array subclass returns a plain Array, so b.class is Array (previously Bag). "
        "Output: [3, nil, true, Array]. Ruby 2.5/2.6 prints [{:x=>3, :y=>4}, 0, false, Bag].")
code = r'''# Ruby 3.3 semantics of each expression (see explanation for the NEWS entries):
pt_x = 3              # Struct keyword init without keyword_init: true (Ruby >= 3.2)
first = "nil"         # Hash#shift on empty hash returns nil, ignoring the default (Ruby >= 3.2)
frozen = "true"       # all Range objects are frozen (Ruby >= 3.0)
klass = "Array"       # Array#flatten on a subclass instance returns Array (Ruby >= 3.0)
print("[%d, %s, %s, %s]" % (pt_x, first, frozen, klass))
'''
mk('turn40.json', q, 'text', '[3, nil, true, Array]', [], expl, code=code, miss=35, wrong='[3, 0, true, Array]')
