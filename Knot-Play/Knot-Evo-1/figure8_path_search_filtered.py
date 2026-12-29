from sage.all import BraidGroup, Link, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, "A")
A = R.gen()
_V_CACHE = {}


def V(word, n):
    key = (n, tuple(word))
    if key in _V_CACHE:
        return _V_CACHE[key]
    if n == 1:
        assert not word
        value = R(1)
    else:
        value = BraidGroup(n)(list(word)).jones_polynomial(
            skein_normalization=True, variab=A
        )
    _V_CACHE[key] = value
    return value


def next_states(word, n, max_len=14, cap=5, reject_jones_one=True):
    states = []
    # stabilization=False means no pre-step; stabilization=±1 means append
    # sigma_n^(±1), moving from B_n to B_(n+1), before the local insertion.
    for stab in (0, -1, 1):
        if stab and n >= cap:
            continue
        w = list(word) + ([stab * n] if stab else [])
        nn = n + (1 if stab else 0)
        if components(w, nn) != 1:
            continue
        for cut in range(len(w) + 1):
            for i in range(1, nn):
                for sign in (-1, 1):
                    raw = w[:cut] + [sign * i, sign * i] + w[cut:]
                    red, rn = reduce_closure(raw, nn)
                    if rn > cap or len(red) > max_len:
                        continue
                    if components(red, rn) != 1:
                        continue
                    # The engine's optional Jones-1 rejection applies to the
                    # reduced child, not merely to its raw representative.
                    if reject_jones_one and V(red, rn) == 1:
                        continue
                    assert V(raw, nn) == V(red, rn)
                    states.append(((tuple(red), rn), (stab, cut, i, sign),
                                   (tuple(raw), nn)))
    return states


def search(max_depth=3, reject_jones_one=True, max_states=250000):
    seed = ((1, 1, 1), 2)
    target_v = V([1, -2, 1, -2], 3)
    parents = {seed: None}
    frontier = [seed]
    seen = {seed}
    for depth in range(1, max_depth + 1):
        new = []
        generated = 0
        for state in frontier:
            word, n = state
            for child, action, raw in next_states(
                    word, n, reject_jones_one=reject_jones_one):
                generated += 1
                if child in seen:
                    continue
                seen.add(child)
                parents[child] = (state, action, raw)
                if V(child[0], child[1]) == target_v:
                    path = []
                    cur = child
                    while cur is not None:
                        path.append(cur)
                        link = parents[cur]
                        cur = link[0] if link is not None else None
                    path.reverse()
                    print("TARGET_JONES_FOUND", "depth", depth,
                          "reject_jones_one", reject_jones_one,
                          "generated", generated, "seen", len(seen))
                    for j, s in enumerate(path):
                        print("STATE", j, "n", s[1], "word", list(s[0]),
                              "V", V(s[0], s[1]))
                        if j:
                            link = parents[s]
                            print("  ACTION", link[1], "RAW", list(link[2][0]),
                                  "RAW_N", link[2][1])
                    return path
                new.append(child)
                if len(seen) >= max_states:
                    print("STATE_LIMIT", len(seen))
                    return None
        print("DEPTH", depth, "generated", generated, "new", len(new),
              "seen", len(seen), flush=True)
        frontier = new
    print("NO_TARGET_JONES_WITHIN_SEARCH", "max_depth", max_depth,
          "reject_jones_one", reject_jones_one, "seen", len(seen))
    return None


if __name__ == "__main__":
    search(max_depth=3, reject_jones_one=True)
