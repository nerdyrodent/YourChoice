"""Reproducible checks for the scoped framework computational addendum.

Run with Sage's native Python interpreter from /home/user:
  /opt/conda/envs/sage/bin/python verify_framework_update.py

The figure-eight path is an explicit possible sequence of engine transitions,
not a shortest-path theorem.  SnapPy identification is a separate optional
check because its Python dependencies are not installed in Sage's environment.
"""
import cmath
from sage.all import BraidGroup, Link, LaurentPolynomialRing, ZZ, SR
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, "A")
A = R.gen()


def V_A(word, n):
    if n == 1:
        assert not word
        return R(1)
    return BraidGroup(n)(list(word)).jones_polynomial(
        skein_normalization=True, variab=A
    )


def V_t(word, n):
    return BraidGroup(n)(list(word)).jones_polynomial()


def vkey(word, n):
    # Use exact A-polynomial keys.  Since t=A^4, this is equivalent to the
    # engine's default-t keys and avoids symbolic conversion of negative powers.
    P = V_A(word, n)
    return tuple(sorted(
        (int(e), int(c.numerator()), int(c.denominator()))
        for e, c in P.dict().items() if c
    ))


def make_raw(parent, n, stab, cut, i, sign):
    w = list(parent)
    nn = n
    if stab:
        w.append(stab * n)
        nn += 1
    assert 0 <= cut <= len(w)
    assert 1 <= i < nn
    return w[:cut] + [sign * i, sign * i] + w[cut:], nn


def det_arf(word, n):
    d = abs(int(Link(BraidGroup(n)(list(word))).determinant()))
    assert d % 2 == 1
    arf = 0 if d % 8 in (1, 7) else 1 if d % 8 in (3, 5) else None
    assert arf is not None, (word, n, d)
    return d, arf


def evaluate_t(word, n, z):
    V = V_t(word, n)
    variables = V.variables()
    if not variables:
        assert V == 1
        return V
    assert len(variables) == 1
    return V.subs({variables[0]: z})


# Explicit path from the actual engine seed sigma_1^3, with actions
# (stabilization sign, cut, generator index, insertion sign).
seed = ([1, 1, 1], 2)
actions = [
    (-1, 1, 2, -1),
    (0, 2, 1, 1),
    (0, 0, 1, -1),
]
expected = [
    ([1, -2, -2, 1, 1, -2], 3),
    ([1, -2, 1, 1, -2, 1, 1, -2], 3),
    ([-1, -2, 1, 1, -2, 1, 1, -2], 3),
]
archive = [seed]
archive_keys = {vkey(*seed)}

# The earlier 40-attempt simulation's final archive, in zero-based order.
# This is used only for the separate archive-novelty comparison below.
earlier_archive = [
    (2, [1, 1, 1]),
    (3, [2, 2, 1, 1, 1, 2]),
    (2, [1] * 5),
    (3, [1, 1, 1, -2, -2, -2]),
    (3, [1, 1, 1, -2, -1, -1, -2, -2]),
    (3, [1, 1, 1, 1, 1, -2, -2, -2]),
    (2, [1] * 7),
    (3, [2, 2, 1, 1, 2, 2, 1, 2]),
    (4, [2, 2, 3, 3, 1, 1, 2, 2, 1, 2, 3]),
    (2, [1] * 9),
    (3, [1, 1, 1, 1, 1, -2, -2, -2, -2, -2]),
    (3, [1, 1, 2, 2, 1, -2, -1, -1, -2, -2]),
    (3, [1, 1, 2, 2, 1, 1, 2, 2, 1, 2]),
    (3, [1, 1, 2, 2, 1, -2, -2, -2, -1, -1, -2, -2]),
    (4, [2, 2, 3, 3, 1, 1, 2, 2, 2, 2, 1, 2, 3]),
    (4, [2, 2, 3, 3, 2, 2, 1, 1, 2, 2, 2, 2, 1, 2, 3]),
    (3, [1, 1, 2, 2, 2, 2, 1, -2, -1, -1, -2, -2]),
    (4, [2, 2, -1, -1, 3, 3, 1, 1, 2, 2, 2, 2, 1, 2, 3]),
    (3, [1, -2, -2, -2]),
]
earlier_keys = [vkey(word, n) for n, word in earlier_archive]
assert len(earlier_keys) == len(set(earlier_keys)) == 19
# Distinct Jones polynomials certify pairwise distinct knot types, not merely
# distinct polynomial values.  The equal-Jones case remains undecided.
assert all(components(word, n) == 1 for n, word in earlier_archive)
print("EARLIER_ARCHIVE_DISTINCT_JONES", len(earlier_keys),
      "pairwise_distinct_knot_types", len(earlier_keys))
lambda_sim = 0.08 * (1 - 0.97) + 0.02 * (1 / 7)
for step, (action, target) in enumerate(zip(actions, expected), start=1):
    parent, n = archive[-1]
    raw, rn = make_raw(parent, n, *action)
    reduced, reduced_n = reduce_closure(raw, rn)
    assert components(raw, rn) == components(reduced, reduced_n) == 1
    assert reduced_n == target[1]
    assert tuple(reduced) == tuple(target[0]), (reduced, target)
    assert V_A(raw, rn) == V_A(reduced, reduced_n)
    assert V_A(reduced, reduced_n) != 1
    assert all(V_A(word, n) != V_A(reduced, reduced_n) for word, n in archive)
    key = vkey(reduced, reduced_n)
    novelty = int(key not in archive_keys)
    fitness = novelty - lambda_sim * len(reduced)
    assert novelty == 1 and fitness > 0 and len(reduced) <= 18 and reduced_n <= 4
    archive.append(target)
    archive_keys.add(key)
    print("PATH_STEP_PASS", step, "action", action, "raw", raw,
          "reduced", target, "V_A", V_A(reduced, reduced_n),
          "novelty", novelty, "fitness", fitness)

# Compare the path states with the earlier final archive.  The first two
# intermediate keys were already present; the terminal key was new there.
path_states = [seed] + [(word, n) for word, n in expected]
for j, (word, n) in enumerate(path_states):
    key = vkey(word, n)
    matches = [i for i, old in enumerate(earlier_keys) if old == key]
    print("EARLIER_ARCHIVE_MATCH", j, matches)
    if j == 0:
        assert matches == [0]
    elif j == 1:
        assert matches == [11]
    elif j == 2:
        assert matches == [16]
    else:
        assert matches == []

terminal, tn = expected[-1]
L = Link(BraidGroup(tn)(terminal))
assert L.get_knotinfo() == Link(BraidGroup(3)([1, -2, 1, -2])).get_knotinfo()
print("TERMINAL_KNOTINFO", L.get_knotinfo())
print("TERMINAL_DET", L.determinant())
print("TERMINAL_SIGNATURE", L.signature())
print("TERMINAL_ALEXANDER", L.alexander_polynomial())
print("TERMINAL_JONES_T", BraidGroup(tn)(terminal).jones_polynomial())

# Cross-check the default-t conversion used by the engine on representative
# knots.  Use exact exponent arithmetic: A=t^(1/4), so A^e maps to t^(e/4).
RT = LaurentPolynomialRing(ZZ, 't')
t = RT.gen()
for word, n in [seed, expected[0], expected[1], expected[2], ([1, -2, 1, -2], 3)]:
    va = V_A(word, n)
    vt = V_t(word, n)
    assert len(vt.variables()) == 1
    converted = RT(0)
    for exponent, coefficient in va.dict().items():
        e4 = int(exponent)
        assert e4 % 4 == 0, (word, n, exponent)
        converted += RT(int(coefficient)) * t**(e4 // 4)
    assert converted == RT(vt), (word, n, converted, vt)
    print("NORMALIZATION_CONVERSION_PASS", n, word, vt)

# The proposed root of unity is degenerate in the proof's q=A^4 variable.
root = cmath.exp(1j * cmath.pi / 3)
print("ROOT_A12_MINUS_1", root**12 - 1)
assert abs(root**12 - 1) < 1e-12

# Arf is checked using det(K) mod 8 and the default-t Jones value V_t(i).
for name, word, n in [
    ("unknot", [1], 2),
    ("trefoil", [1, 1, 1], 2),
    ("figure8", [1, -2, 1, -2], 3),
    ("torus_2_5", [1] * 5, 2),
    ("torus_2_7", [1] * 7, 2),
    ("torus_2_9", [1] * 9, 2),
]:
    d, arf = det_arf(word, n)
    at_i = evaluate_t(word, n, SR(1j))
    assert at_i == (-1 if arf else 1), (name, d, arf, at_i)
    print("ARF_CHECK_PASS", name, "det", d, "Arf", arf, "V_t(i)", at_i)

# Explicit counterexamples to a universal Arf flip under sigma_1^±2.
for m, insertion_sign in [(3, 1), (5, -1), (7, 1)]:
    parent = [1] * m
    child = [1] * (m + 2 * insertion_sign)
    pd, pa = det_arf(parent, 2)
    cd, ca = det_arf(child, 2)
    assert pa == ca
    print("ARF_NO_UNIVERSAL_FLIP", m, insertion_sign,
          "parent", (pd, pa), "child", (cd, ca))

print("FRAMEWORK_UPDATE_CHECKS_PASS")
