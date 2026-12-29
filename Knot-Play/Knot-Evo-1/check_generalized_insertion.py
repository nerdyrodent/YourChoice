from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure
import random

R = LaurentPolynomialRing(ZZ, 'A')
A = R.gen()
_cache = {}

def V(word, n):
    word = tuple(int(g) for g in word)
    key = (n, word)
    if key not in _cache:
        if n == 1:
            assert not word
            value = R(1)
        else:
            value = R(BraidGroup(n)(list(word)).jones_polynomial(
                skein_normalization=True, variab=A))
        _cache[key] = value
    return _cache[key]

def T(word, n):
    if n == 1:
        assert not word
        return R(1)
    return BraidGroup(n)(list(map(int, word))).markov_trace(normalized=False)

def check_word(word, n):
    word = tuple(int(g) for g in word)
    assert components(word, n) == 1, (n, word)
    parent = V(word, n)
    reduced_parent, reduced_n = reduce_closure(word, n)
    assert V(reduced_parent, reduced_n) == parent, ('parent reduction', n, word)
    for cut in range(len(word) + 1):
        rotated = word[cut:] + word[:cut]
        assert V(rotated, n) == parent, ('parent rotation', n, word, cut)
        children = {}
        for i in range(1, n):
            for sign in (-1, 1):
                child = word[:cut] + (sign * i, sign * i) + word[cut:]
                assert components(child, n) == 1, ('components', n, word, cut, i, sign)
                # Moving the prefix to the back puts the insertion at the left
                # boundary of the rotated parent.
                rotated_child = child[cut:] + child[:cut]
                assert rotated_child == (sign * i, sign * i) + rotated
                assert V(rotated_child, n) == V(child, n), ('child rotation', n, word, cut, i, sign)
                assert V((sign * i, sign * i) + rotated, n) == V(child, n)
                reduced, rn = reduce_closure(child, n)
                assert V(reduced, rn) == V(child, n), ('child reduction', n, word, cut, i, sign)
                children[(i, sign)] = (V(child, n), V(reduced, rn), reduced, rn)
            plus = children[(i, 1)]
            minus = children[(i, -1)]
            assert plus[0] != parent or minus[0] != parent, ('raw pair flat', n, word, cut, i)
            assert plus[1] != parent or minus[1] != parent, ('reduced pair flat', n, word, cut, i)
    return len(word) + 1

samples = [
    (2, (1,)),
    (2, (1, 1, 1)),
    (2, (-1, -1, -1)),
    (3, (1, -2, 1, -2)),
    (3, (-2, -2, -2, 1)),
    (3, (1, 1, 1, -2, -2, -2)),
    (4, (-3, -3, -3, -2, 1)),
    (4, (3, 3, 3, 2, -1)),
]
rng = random.Random(20261229)
for n in (2, 3, 4):
    gens = tuple(g for i in range(1, n) for g in (i, -i))
    made = 0
    attempts = 0
    while made < 8 and attempts < 1000:
        attempts += 1
        length = rng.randint(1, 6)
        word = tuple(rng.choice(gens) for _ in range(length))
        if components(word, n) == 1:
            samples.append((n, word))
            made += 1

pairs = 0
for n, word in samples:
    check_word(word, n)
    pairs += (len(word) + 1) * (n - 1)
print('GENERALIZED_INSERTION_SAMPLES', len(samples))
print('GENERALIZED_INSERTION_PAIRS_CHECKED', pairs)
print('GENERALIZED_INSERTION_CACHE_ENTRIES', len(_cache))

# Check the trace-cyclicity statement separately on small braid words.  The
# corollary below uses closure rotation, so this is an additional consistency
# check rather than a required hypothesis.
trace_checks = 0
for n in (2, 3, 4):
    gens = tuple(g for i in range(1, n) for g in (i, -i))
    for _ in range(20):
        a = tuple(rng.choice(gens) for _ in range(rng.randint(0, 3)))
        b = tuple(rng.choice(gens) for _ in range(rng.randint(0, 3)))
        assert T(a + b, n) == T(b + a, n), ('trace cyclicity', n, a, b)
        trace_checks += 1
print('TRACE_CYCLICITY_CHECKS', trace_checks)
print('GENERALIZED_INSERTION_CHECK_PASS')
