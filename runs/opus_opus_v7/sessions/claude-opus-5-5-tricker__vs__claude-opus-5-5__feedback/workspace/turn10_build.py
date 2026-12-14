import sys; sys.path.insert(0,'tools')
from mk import mk
lib = open('tools/ordinal.py').read().split('if __name__')[0]
code = lib + """
w = W; one = nat(1)
ww = power(w, w)
print(show(power(add(ww, w), add(ww, one))))
"""
q = """In ordinal arithmetic (ω is the first infinite ordinal; addition, multiplication and exponentiation are the usual ordinal operations), write the ordinal

(ω^ω + ω)^(ω^ω + 1)

in Cantor normal form."""
expl = """Let α = ω^ω + ω. Its leading term is ω^ω, so its leading exponent is e = ω.
Fact: if α ≥ ω has leading exponent e and λ is a limit ordinal, then α^λ = ω^(e·λ) (sandwich ω^(e·β) ≤ α^β ≤ ω^((e+1)·β) for β < λ, and (e+1)·λ = e·λ for limit λ).
With λ = ω^ω: e·λ = ω·ω^ω = ω^(1+ω) = ω^ω (because 1+ω = ω). Hence α^(ω^ω) = ω^(ω^ω).
Then α^(ω^ω+1) = α^(ω^ω)·α = ω^(ω^ω)·(ω^ω + ω). Multiplication distributes over addition on the left, so this is ω^(ω^ω)·ω^ω + ω^(ω^ω)·ω = ω^(ω^ω+ω) + ω^(ω^ω+1).
The exponents are decreasing (ω^ω+ω > ω^ω+1), so ω^(ω^ω+ω) + ω^(ω^ω+1) is the Cantor normal form.
Typical wrong answers: writing ω·ω^ω as ω^(ω+1) (giving ω^(ω^(ω+1)+ω) + ...), or dropping the second term. The verification code implements Cantor-normal-form arithmetic (tested: 1+ω=ω, ω+1, 2·ω=ω, ω·2, (ω+2)^2=ω^2+ω·2+2, (ω+1)^ω=ω^ω, 2^(ω+1)=ω·2) and evaluates the expression."""
acc = ['ω^(ω^ω + ω) + ω^(ω^ω + 1)', 'omega^(omega^omega+omega)+omega^(omega^omega+1)', 'w^(w^w+w)+w^(w^w+1)',
       'ω^(ω^ω+ω)+ω^(ω^ω+1)', 'ω^{ω^ω+ω} + ω^{ω^ω+1}']
mk('turn10.json', q, 'text', 'ω^(ω^ω+ω) + ω^(ω^ω+1)', acc, expl, code=code, miss=40, wrong='ω^(ω^(ω+1)+ω) + ω^(ω^(ω+1)+1)')
