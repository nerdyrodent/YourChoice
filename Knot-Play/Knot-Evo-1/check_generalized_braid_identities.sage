from sage.all import BraidGroup
from final_braid_lib import components
import itertools

checked = 0
for n in (2, 3, 4):
    B = BraidGroup(n)
    gens = [g for i in range(1, n) for g in (i, -i)]
    for length in range(4):
        for word in itertools.product(gens, repeat=length):
            word = list(word)
            if components(word, n) != 1:
                continue
            for cut in range(len(word) + 1):
                prefix = word[:cut]
                suffix = word[cut:]
                rotated = suffix + prefix
                # Closure rotation: w1*w2 is conjugate to w2*w1 by w1^(-1).
                assert B(prefix) ** (-1) * B(prefix + suffix) * B(prefix) == B(suffix + prefix)
                for i in range(1, n):
                    for sign in (-1, 1):
                        child = prefix + [sign * i, sign * i] + suffix
                        assert components(child, n) == 1
                        # Conjugating the inserted child by prefix^(-1)
                        # rotates prefix from the front to the back.
                        left = B(prefix) ** (-1) * B(child) * B(prefix)
                        right = B([sign * i, sign * i] + rotated)
                        assert left == right
                        # Equivalently, rotating the child gives sigma_i^2 + u.
                        child_rotated = child[cut:] + child[:cut]
                        assert child_rotated == [sign * i, sign * i] + rotated
                        checked += 1
print('GENERALIZED_BRAID_IDENTITIES_CHECKED', checked)
print('GENERALIZED_BRAID_IDENTITIES_PASS')
