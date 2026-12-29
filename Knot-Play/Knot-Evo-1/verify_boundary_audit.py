"""Independent public-Sage verification of the boundary rule on all audit parents.

Each shard is processed by a separate worker.  For every parent, recompute the
parent and both raw boundary children using the public braid-level Jones
method with skein normalization.  Also compare the two recorded outcome flags.
"""
import json
import os
import sys
from multiprocessing import Pool
from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, 'A')
A = R.gen()
SHARDS = [f'/home/user/exhaustive_shard{i}.json.records.jsonl' for i in range(8)]


def vkey(word, n):
    word = [int(g) for g in word]
    assert components(word, n) == 1, (n, word, components(word, n))
    if n == 1:
        assert not word
        return ((0, 1),)
    V = BraidGroup(n)(word).jones_polynomial(skein_normalization=True, variab=A)
    V = R(V)
    return tuple(sorted((int(e), int(c)) for e, c in V.dict().items() if c != 0))


def work(path):
    parents = 0
    children = 0
    flag_mismatches = []
    flat = []
    reduced_checked = 0
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            n = int(r['n'])
            word = [int(g) for g in r['word']]
            p = vkey(word, n)
            plus_word = [1, 1] + word
            minus_word = [-1, -1] + word
            plus = vkey(plus_word, n)
            minus = vkey(minus_word, n)
            flags = {(int(c), int(i), int(s)): int(flag)
                     for c, i, s, flag in r['outcomes']}
            actual_plus = int(plus != p)
            actual_minus = int(minus != p)
            if flags[(0, 1, 1)] != actual_plus or flags[(0, 1, -1)] != actual_minus:
                flag_mismatches.append((n, word, 'recorded flags disagree'))
            if not actual_plus and not actual_minus:
                flat.append((n, word))
            parents += 1
            children += 2
            # Independently check raw versus reduced Jones on a deterministic
            # subset, including both signs and varied braid indices.
            if parents % 97 == 0:
                for raw in (plus_word, minus_word):
                    reduced, rn = reduce_closure(raw, n)
                    assert components(raw, n) == components(reduced, rn) == 1
                    assert vkey(raw, n) == vkey(reduced, rn), (n, raw, rn, reduced)
                    reduced_checked += 1
    return {
        'path': path, 'parents': parents, 'children': children,
        'flag_mismatches': flag_mismatches[:10],
        'flag_mismatch_count': len(flag_mismatches),
        'flat_count': len(flat), 'flat_examples': flat[:10],
        'reduced_checked': reduced_checked,
    }


def main():
    with Pool(processes=min(8, len(SHARDS))) as pool:
        results = pool.map(work, SHARDS)
    total_parents = sum(x['parents'] for x in results)
    total_children = sum(x['children'] for x in results)
    mismatches = sum(x['flag_mismatch_count'] for x in results)
    flat = sum(x['flat_count'] for x in results)
    reduced = sum(x['reduced_checked'] for x in results)
    print('BOUNDARY_SHARD_RESULTS', json.dumps(results, indent=2), flush=True)
    print('BOUNDARY_AUDIT_TOTALS', total_parents, total_children,
          'flag_mismatches', mismatches, 'flat', flat,
          'raw_reduced_checks', reduced, flush=True)
    assert total_parents == 72672
    assert total_children == 145344
    assert mismatches == 0
    assert flat == 0
    print('INDEPENDENT_BOUNDARY_AUDIT_PASS', flush=True)


if __name__ == '__main__':
    main()
