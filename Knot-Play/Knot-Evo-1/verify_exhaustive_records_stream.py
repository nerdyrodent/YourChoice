"""Bounded-memory independent verification of one exhaustive-audit shard.

Run with Sage's native Python interpreter:
  /opt/conda/envs/sage/bin/python verify_exhaustive_records_stream.py SHARD_INDEX OUTPUT.json RAW_SAMPLES CACHE_SIZE [MAX_PARENTS]

The worker does not use the exhaustive audit's cache or stored child keys.  It
recomputes each parent and reduced-child Jones polynomial from its braid word,
then compares the result with the recorded outcome flag.  A reservoir sample
also checks the Jones polynomial before and after engine reduction.
"""
import json
import os
import random
import sys
import time
from collections import Counter
from functools import lru_cache

from sage.all import BraidGroup, LaurentPolynomialRing, ZZ
from final_braid_lib import components, reduce_closure

R = LaurentPolynomialRing(ZZ, 'A')
A = R.gen()
PARENT_PATHS = [
    '/home/user/b3_l8.json.records.jsonl',
    '/home/user/b3_l10.json.records.jsonl',
    '/home/user/b4_l5.json.records.jsonl',
    '/home/user/b4_l7.json.records.jsonl',
]
SEED = 20261229


def vkey(value):
    if value.parent() != R:
        value = R(value)
    return tuple(sorted(
        (int(exponent), int(coefficient.numerator()), int(coefficient.denominator()))
        for exponent, coefficient in value.dict().items() if coefficient != 0
    ))


def as_key(value):
    return tuple(tuple(row) for row in value)


def make_jones_key(cache_size):
    @lru_cache(maxsize=cache_size)
    def jones_key(n, word):
        n = int(n)
        word = tuple(int(g) for g in word)
        if components(word, n) != 1:
            raise ValueError(('not a one-component closure', n, word))
        if n == 1:
            if word:
                raise ValueError(('nonempty B_1 word', word))
            return vkey(R(1))
        # Exact A normalization; the public default t normalization uses A=t^(1/4).
        value = BraidGroup(n)(list(word)).jones_polynomial(
            skein_normalization=True, variab=A)
        return vkey(R(value))
    return jones_key


def expected_parents():
    expected = set()
    for path in PARENT_PATHS:
        with open(path) as handle:
            for line in handle:
                record = json.loads(line)
                assert record['status'] == 'witness' and not record.get('errors')
                expected.add((int(record['parent_n']), tuple(record['parent'])))
    assert len(expected) == 72672, len(expected)
    return expected


def main():
    if len(sys.argv) < 3:
        raise SystemExit('usage: SHARD_INDEX OUTPUT.json [RAW_SAMPLES] [CACHE_SIZE] [MAX_PARENTS]')
    shard_index = int(sys.argv[1])
    output_path = sys.argv[2]
    raw_sample_size = int(sys.argv[3]) if len(sys.argv) > 3 else 250
    cache_size = int(sys.argv[4]) if len(sys.argv) > 4 else 5000
    max_parents = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    if not 0 <= shard_index < 8:
        raise ValueError(shard_index)
    if raw_sample_size < 0 or cache_size < 1 or max_parents < 0:
        raise ValueError('negative sample/cache/parent argument')

    shard_path = f'/home/user/exhaustive_shard{shard_index}.json'
    records_path = shard_path + '.records.jsonl'
    with open(shard_path) as handle:
        summary = json.load(handle)
    assert summary['complete'] is True and summary['stopped_early'] is False
    assert summary['processed_parents'] == summary['selected_parents'] == 9084
    expected = expected_parents()
    jones_key = make_jones_key(cache_size)
    rng = random.Random(SEED + shard_index)

    seen = set()
    recorded_counts = Counter()
    actual_counts = Counter()
    raw_samples = []
    flag_mismatches = []
    parent_key_mismatches = []
    flat_parents = []
    raw_reduced_mismatches = []
    mismatch_count = 0
    parent_key_mismatch_count = 0
    flat_count = 0
    raw_reduced_mismatch_count = 0
    outcome_count = 0
    processed = 0
    started = time.time()

    with open(records_path) as handle:
        for line in handle:
            record = json.loads(line)
            n = int(record['n'])
            word = tuple(int(g) for g in record['word'])
            parent = (n, word)
            assert parent in expected, ('unexpected parent', parent)
            assert parent not in seen, ('duplicate parent', parent)
            seen.add(parent)
            assert components(word, n) == 1
            fixed, fixed_n = reduce_closure(word, n)
            assert fixed_n == n and tuple(fixed) == word, ('parent not fixed', parent)

            parent_key = jones_key(n, word)
            # The audit recorded keys in the default t normalization.  For a
            # knot, t = A^4, so multiplying exponents by four converts keys.
            recorded_parent_key = tuple(sorted(
                (4 * int(exponent), int(numerator), int(denominator))
                for exponent, numerator, denominator in record['parent_vkey']
                if int(numerator) != 0
            ))
            if recorded_parent_key != parent_key:
                parent_key_mismatch_count += 1
                if len(parent_key_mismatches) < 20:
                    parent_key_mismatches.append({
                        'parent': parent, 'reason': 'stored parent key mismatch',
                        'recorded_t_key': record['parent_vkey'],
                        'recomputed_A_key': parent_key,
                    })

            outcomes = record['outcomes']
            expected_total = (len(word) + 1) * (n - 1) * 2
            assert len(outcomes) == expected_total == record['total_children']
            expected_outcomes = [
                (cut, generator, sign)
                for cut in range(len(word) + 1)
                for generator in range(1, n)
                for sign in (-1, 1)
            ]
            assert [(cut, generator, sign) for cut, generator, sign, flag in outcomes] == expected_outcomes

            local_same = local_different = 0
            actual_same = actual_different = 0
            for cut, generator, sign, flag in outcomes:
                assert flag in (0, 1), ('bad outcome flag', parent, cut, generator, sign, flag)
                raw = list(word[:cut]) + [sign * generator, sign * generator] + list(word[cut:])
                reduced, reduced_n = reduce_closure(raw, n)
                assert components(raw, n) == components(reduced, reduced_n) == 1
                child_key = jones_key(reduced_n, tuple(reduced))
                actual = int(child_key != parent_key)
                if actual != flag:
                    mismatch_count += 1
                    if len(flag_mismatches) < 20:
                        flag_mismatches.append({
                            'parent': parent, 'cut': cut, 'generator': generator,
                            'sign': sign, 'recorded': flag, 'recomputed': actual,
                        })
                if flag:
                    local_different += 1
                else:
                    local_same += 1
                if actual:
                    actual_different += 1
                else:
                    actual_same += 1
                recorded_counts['children'] += 1
                actual_counts['children'] += 1
                outcome_count += 1

                if raw_sample_size:
                    if len(raw_samples) < raw_sample_size:
                        raw_samples.append((n, raw, reduced_n, tuple(reduced)))
                    else:
                        chosen = rng.randrange(outcome_count)
                        if chosen < raw_sample_size:
                            raw_samples[chosen] = (n, raw, reduced_n, tuple(reduced))

            assert local_same == record['same_children']
            assert local_different == record['different_children']
            assert local_same + local_different == expected_total
            recorded_counts['same'] += local_same
            recorded_counts['different'] += local_different
            actual_counts['same'] += actual_same
            actual_counts['different'] += actual_different
            if actual_different == 0:
                flat_count += 1
                if len(flat_parents) < 20:
                    flat_parents.append(parent)
            processed += 1
            if max_parents and processed >= max_parents:
                break
            if processed % 500 == 0:
                info = jones_key.cache_info()
                print('PROGRESS', shard_index, processed, 'outcomes', outcome_count,
                      'cache', info.currsize, 'hits', info.hits, 'misses', info.misses,
                      'seconds', round(time.time() - started, 2), flush=True)

    # The sample is drawn only from processed records.  This option is for
    # smoke tests; production runs omit MAX_PARENTS.
    for n, raw, reduced_n, reduced in raw_samples:
        raw_key = jones_key(n, tuple(raw))
        reduced_key = jones_key(reduced_n, reduced)
        if raw_key != reduced_key:
            raw_reduced_mismatch_count += 1
            if len(raw_reduced_mismatches) < 20:
                raw_reduced_mismatches.append({
                    'n': n, 'raw': raw, 'reduced_n': reduced_n,
                    'reduced': list(reduced),
                })

    expected_processed = max_parents if max_parents else summary['selected_parents']
    processing_complete = processed == expected_processed
    if not max_parents:
        processing_complete = processing_complete and len(seen) == 9084
    cache_info = jones_key.cache_info()
    verification_pass = (
        processing_complete
        and parent_key_mismatch_count == 0
        and mismatch_count == 0
        and flat_count == 0
        and raw_reduced_mismatch_count == 0
        and recorded_counts['children'] == actual_counts['children']
        and recorded_counts['same'] == actual_counts['same']
        and recorded_counts['different'] == actual_counts['different']
    )
    if not max_parents:
        verification_pass = verification_pass and (
            recorded_counts['children'] == summary['counts']['children']
            and recorded_counts['same'] == summary['counts']['same']
            and recorded_counts['different'] == summary['counts']['different']
            and summary['counts']['errors'] == 0
            and summary['counts']['flat'] == 0
            and summary['counts']['incomplete'] == 0
        )

    result = {
        'shard': shard_index,
        'shard_path': shard_path,
        'processing_complete': processing_complete,
        'verification_pass': verification_pass,
        'parents': processed,
        'parent_words': sorted(seen),
        'outcomes': outcome_count,
        'recorded_counts': dict(recorded_counts),
        'actual_counts': dict(actual_counts),
        'parent_key_mismatch_count': parent_key_mismatch_count,
        'parent_key_mismatches': parent_key_mismatches,
        'flag_mismatch_count': mismatch_count,
        'flag_mismatches': flag_mismatches,
        'flat_parent_count': flat_count,
        'flat_parents': flat_parents,
        'raw_reduced_checked': len(raw_samples),
        'raw_reduced_mismatch_count': raw_reduced_mismatch_count,
        'raw_reduced_mismatches': raw_reduced_mismatches,
        'cache': {
            'maxsize': cache_info.maxsize, 'currsize': cache_info.currsize,
            'hits': cache_info.hits, 'misses': cache_info.misses,
        },
        'elapsed_seconds': round(time.time() - started, 3),
        'max_parents_smoke_test': max_parents,
    }
    with open(output_path, 'w') as handle:
        json.dump(result, handle, indent=2)
    print('SHARD_RESULT', json.dumps({k: v for k, v in result.items() if k != 'parent_words'}), flush=True)
    if not verification_pass:
        raise AssertionError(('shard verification failed', shard_index, result))
    print('SHARD_SYMBOLIC_VERIFICATION_PASS', shard_index, flush=True)


if __name__ == '__main__':
    main()
