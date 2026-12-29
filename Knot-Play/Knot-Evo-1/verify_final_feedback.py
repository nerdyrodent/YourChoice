"""Consolidated final feedback check; run with Sage's Python interpreter."""
import itertools
import sympy as sp
from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

# Algebraic elimination, independently of braid computations.
q, x, y = sp.symbols('q x y', nonzero=True)
z = q**-1*y + (1-q**-1)*x
tp = (1-q)*y + q*x
tm = (1-q**-1)*z + q**-1*x
plus = sp.factor(q*tp-x)
minus = sp.factor(q**-1*tm-x)
assert sp.expand(plus-(q-1)*((q+1)*x-q*y)) == 0
assert sp.expand(q**3*minus-(q-1)*(y-(q**2+1)*x)) == 0
assert sp.expand((q**2+1)*x-(1+q**-1)*x-(q**3-1)*x/q) == 0
print('SYMBOLIC_ELIMINATION_PASS', flush=True)

R = LaurentPolynomialRing(ZZ, 'A')
A = R.gen()
D = A**2 + A**(-2)

def V(word, n):
    if n == 1:
        assert not word
        return R(1)
    return R(BraidGroup(n)(list(word)).jones_polynomial(
        skein_normalization=True, variab=A))

def T(word, n):
    if n == 1:
        assert not word
        return R(1)
    return BraidGroup(n)(list(word)).markov_trace(normalized=False)

def check_parent(word, n):
    word = list(word)
    b = BraidGroup(n)(word)
    assert components(word, n) == 1
    e = b.exponent_sum()
    trace = T(word, n)
    assert V(word, n)*D == A**(2*e)*trace
    assert V(word, n).subs(A=1) == 1
    assert trace.subs(A=1) == 2
    # Exact inverse-generator and second-power trace identities.
    positive_trace = T([1]+word, n)
    inverse_trace = T([-1]+word, n)
    qval = A**4
    assert T([1, 1]+word, n) == (1-qval)*positive_trace+qval*trace
    assert inverse_trace == qval**-1*positive_trace+(1-qval**-1)*trace
    assert T([-1, -1]+word, n) == (1-qval**-1)*inverse_trace+qval**-1*trace
    parent = V(word, n)
    raw_values = []
    reduced_values = []
    for sign in (-1, 1):
        child = [sign, sign]+word
        assert components(child, n) == 1
        raw_values.append(V(child, n))
        reduced, rn = reduce_closure(child, n)
        reduced_values.append(V(reduced, rn))
        assert reduced_values[-1] == raw_values[-1]
    assert raw_values[0] != parent or raw_values[1] != parent
    assert reduced_values[0] != parent or reduced_values[1] != parent
    return raw_values, reduced_values

checked = 0
for n in (2, 3, 4):
    gens = [g for i in range(1, n) for g in (i, -i)]
    for length in (1, 2, 3, 4):
        for word in itertools.product(gens, repeat=length):
            if components(word, n) != 1:
                continue
            check_parent(word, n)
            checked += 1
print('EXACT_BOUNDARY_CHECKS', checked, flush=True)

# Check the precise conjugation/rotation statement at arbitrary cuts.
rotation_checks = 0
for n in (2, 3, 4):
    B = BraidGroup(n)
    gens = [g for i in range(1, n) for g in (i, -i)]
    for length in range(4):
        for word in itertools.product(gens, repeat=length):
            word = list(word)
            for cut in range(len(word)+1):
                prefix, suffix = word[:cut], word[cut:]
                child_parent = B(prefix)*B(suffix)
                u = B(suffix+prefix)
                assert B(prefix)**(-1)*child_parent*B(prefix) == u
                assert V(word, n) == V(suffix+prefix, n)
                for i in range(1, n):
                    for sign in (-1, 1):
                        child = prefix+[sign*i, sign*i]+suffix
                        assert B(prefix)**(-1)*B(child)*B(prefix) == B([sign*i, sign*i]+suffix+prefix)
                        assert components(child, n) == components(word, n)
                        rotated_child = child[cut:]+child[:cut]
                        assert rotated_child == [sign*i, sign*i]+suffix+prefix
                        assert V(child, n) == V(rotated_child, n)
                        rotation_checks += 1
print('EXACT_ROTATION_CHECKS', rotation_checks, flush=True)
print('FINAL_FEEDBACK_VERIFICATION_PASS', flush=True)
