"""Consolidated independent audit for the boundary two-sign theorem.

Run with Sage's native Python interpreter:
  /opt/conda/envs/sage/bin/python final_math_audit.py
"""
import random
import sympy as sp
from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

# ---- Symbolic elimination, independent of the finite searches. ----
q, x, y = sp.symbols('q x y')
z = sp.expand(q**-1*y + (1-q**-1)*x)
tp = sp.expand((1-q)*y + q*x)
tm = sp.expand((1-q**-1)*z + q**-1*x)
plus_num = sp.factor(sp.expand(q*tp-x))
minus_num = sp.factor(sp.expand(q**-1*tm-x))
assert sp.expand(plus_num - (q-1)*((q+1)*x-q*y)) == 0
assert sp.expand(minus_num - (q-1)*(y-(q**2+1)*x)/q**3) == 0
yp = (1+1/q)*x
ym = (q**2+1)*x
assert sp.expand(ym-yp - (q**3-1)*x/q) == 0
print('BOUNDARY_SYMBOLIC_PASS', flush=True)
print('PLUS_NUMERATOR', plus_num, flush=True)
print('MINUS_NUMERATOR', minus_num, flush=True)

R = LaurentPolynomialRing(ZZ, 'A')
A = R.gen()
D = A**2 + A**(-2)


def V(word, n):
    """Public Sage braid-level Jones polynomial in the A normalization."""
    if n == 1:
        assert not word
        return R(1)
    return R(BraidGroup(n)(list(word)).jones_polynomial(
        skein_normalization=True, variab=A))


def T(word, n):
    return BraidGroup(n)(list(word)).markov_trace(normalized=False)


def check_knot(word, n):
    """Check the exact source formulas and both raw boundary children."""
    word = list(word)
    assert components(word, n) == 1
    b = BraidGroup(n)(word)
    e = b.exponent_sum()
    x = T(word, n)
    y = T([1]+word, n)
    z = T([-1]+word, n)
    # Sage's _jones_polynomial source: (-1)^(c-1) A^(2e) T / D.
    assert V(word, n)*D == A**(2*e)*x
    assert V(word, n).subs(A=1) == 1
    assert x.subs(A=1) == 2
    assert T([1, 1]+word, n) == (1-A**4)*y+A**4*x
    assert z == A**-4*y+(1-A**-4)*x
    assert T([-1, -1]+word, n) == (1-A**-4)*z+A**-4*x
    vp = V([1, 1]+word, n)
    vm = V([-1, -1]+word, n)
    assert vp != V(word, n) or vm != V(word, n), (n, word)
    return int(vp != V(word, n)), int(vm != V(word, n))


# ---- Randomized knot-word check, including exact normalization identities. ----
rng = random.Random(4021)
checked = 0
both = 0
exactly_one = 0
for n in (2, 3, 4, 5, 6, 7):
    gens = [g for i in range(1, n) for g in (i, -i)]
    for length in (1, 2, 3, 4, 5, 6, 8, 10):
        for _ in range(100):
            word = [rng.choice(gens) for _ in range(length)]
            if components(word, n) != 1:
                continue
            plus, minus = check_knot(word, n)
            assert plus+minus >= 1
            checked += 1
            both += int(plus == 1 and minus == 1)
            exactly_one += int(plus+minus == 1)
print('RANDOM_BOUNDARY_AUDIT_PASS', checked,
      'both', both, 'exactly_one', exactly_one, flush=True)

# ---- Recompute all outcomes for the eight minimum-count parents. ----
parents = [
    [-2, -1, 2, 1], [-2, 1, 2, -1], [-1, -2, 1, 2], [-1, 2, 1, -2],
    [1, -2, -1, 2], [1, 2, -1, -2], [2, -1, -2, 1], [2, 1, -2, -1],
]
for word in parents:
    n = 3
    parent_v = V(word, n)
    same = different = 0
    for cut in range(len(word)+1):
        for i in (1, 2):
            for sign in (-1, 1):
                raw = word[:cut]+[sign*i, sign*i]+word[cut:]
                reduced, rn = reduce_closure(raw, n)
                assert components(raw, n) == components(reduced, rn) == 1
                assert V(raw, n) == V(reduced, rn)
                if V(raw, n) == parent_v:
                    same += 1
                else:
                    different += 1
    assert (same, different) == (10, 10), (word, same, different)
    print('EXTREMAL_PARENT_PASS', word, same, different, flush=True)
print('FINAL_MATH_AUDIT_PASS', flush=True)
