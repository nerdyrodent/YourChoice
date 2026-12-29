from sage.all import BraidGroup, Link, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, "A")
A = R.gen()


def V(word, n):
    if n == 1:
        assert not word
        return R(1)
    return BraidGroup(n)(list(word)).jones_polynomial(
        skein_normalization=True, variab=A
    )


def make_raw(parent, n, stab, cut, i, sign):
    w = list(parent)
    nn = n
    if stab:
        w.append(stab * n)
        nn += 1
    assert 0 <= cut <= len(w)
    assert 1 <= i < nn
    raw = w[:cut] + [sign * i, sign * i] + w[cut:]
    return raw, nn


parents = [
    ([1, 1, 1], 2),
    ([1, -2, -2, 1, 1, -2], 3),
    ([1, -2, 1, 1, -2, 1, 1, -2], 3),
]
actions = [
    (-1, 1, 2, -1),
    (0, 2, 1, 1),
    (0, 0, 1, -1),
]
expected_children = [
    ([1, -2, -2, 1, 1, -2], 3),
    ([1, -2, 1, 1, -2, 1, 1, -2], 3),
    ([-1, -2, 1, 1, -2, 1, 1, -2], 3),
]
for j, ((parent, n), action, expected) in enumerate(
        zip(parents, actions, expected_children), start=1):
    raw, rn = make_raw(parent, n, *action)
    reduced, reduced_n = reduce_closure(raw, rn)
    print("STEP", j, "parent", parent, "n", n, "action", action)
    print("  post-stab/insertion raw", raw, "n", rn)
    print("  reduced", list(reduced), "n", reduced_n, "expected", expected)
    print("  components", components(raw, rn), components(reduced, reduced_n))
    print("  V raw", V(raw, rn))
    print("  V reduced", V(reduced, reduced_n))
    print("  V parent", V(parent, n))
    assert components(raw, rn) == components(reduced, reduced_n) == 1
    assert reduced_n == expected[1]
    assert tuple(reduced) == tuple(expected[0]), (reduced, expected)
    assert V(raw, rn) == V(reduced, reduced_n)
    assert V(reduced, reduced_n) != 1

terminal, tn = expected_children[-1]
L = Link(BraidGroup(tn)(terminal))
print("TERMINAL", terminal, tn)
print("  KNOTINFO", L.get_knotinfo())
print("  DET", L.determinant())
print("  SIGNATURE", L.signature())
print("  ALEXANDER", L.alexander_polynomial())
print("  JONES", BraidGroup(tn)(terminal).jones_polynomial())
print("PATH_TRANSITION_CHECK_PASS")
