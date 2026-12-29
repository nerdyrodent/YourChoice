from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, "A")
A = R.gen()


def V(word, n):
    return BraidGroup(n)(word).jones_polynomial(
        skein_normalization=True, variab=A
    )


cases = [
    ([-2, -2, -2, 1], 3),
    ([2, 2, 2, -1], 3),
    ([-3, -3, -3, -2, 1], 4),
    ([3, 3, 3, 2, -1], 4),
]

for word, n in cases:
    parent_v = V(word, n)
    assert components(word, n) == 1
    print("PARENT", n, word, "V", parent_v)
    # These are explicit fixed-sign counterexamples, not a general sign
    # selection rule.  The flat insertion sign is negative for the first
    # member of each mirrored pair and positive for the second.
    flat_sign = -1 if word[0] < 0 else 1
    other_sign = -flat_sign
    for sign in (flat_sign, other_sign):
        raw = [sign, sign] + word
        reduced, reduced_n = reduce_closure(raw, n)
        raw_same = V(raw, n) == parent_v
        reduced_same = V(reduced, reduced_n) == parent_v
        print(
            " INSERT", sign, "raw", raw, "reduced", reduced_n,
            list(reduced), "raw_same", raw_same,
            "reduced_same", reduced_same, "child_V", V(reduced, reduced_n),
        )
        assert raw_same == reduced_same
        if sign == flat_sign:
            assert raw_same and reduced_same
            assert components(raw, n) == components(reduced, reduced_n) == 1
        else:
            assert not raw_same and not reduced_same

# Check the specifically displayed reductions and normalizations in the report.
assert reduce_closure([-1, -1, -2, -2, -2, 1], 3) == ((-1, -2, -2, -2), 3)
assert reduce_closure([1, 1, 2, 2, 2, -1], 3) == ((1, 2, 2, 2), 3)
assert reduce_closure([-1, -1, -3, -3, -3, -2, 1], 4) == (
    (-1, -3, -3, -3, -2), 4
)
assert reduce_closure([1, 1, 3, 3, 3, 2, -1], 4) == (
    (1, 3, 3, 3, 2), 4
)
print("FIXED_SIGN_EXAMPLES_PASS")
