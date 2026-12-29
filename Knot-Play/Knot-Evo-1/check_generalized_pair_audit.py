import json
from collections import Counter

parents = 0
pairs = 0
violations = []
min_different = None
min_examples = []
by_shape = Counter()
for shard in range(8):
    path = f'/home/user/exhaustive_shard{shard}.json.records.jsonl'
    with open(path) as handle:
        for line in handle:
            r = json.loads(line)
            n = int(r['n'])
            word = [int(g) for g in r['word']]
            outcomes = r['outcomes']
            expected = (len(word) + 1) * (n - 1) * 2
            assert len(outcomes) == expected, (n, word, len(outcomes), expected)
            flags = {(int(cut), int(i), int(sign)): int(flag)
                     for cut, i, sign, flag in outcomes}
            assert len(flags) == expected
            for cut in range(len(word) + 1):
                for i in range(1, n):
                    plus = flags[(cut, i, 1)]
                    minus = flags[(cut, i, -1)]
                    pairs += 1
                    if not (plus or minus):
                        violations.append((n, word, cut, i))
            different = sum(int(flag) for flag in flags.values())
            minimum = (len(word) + 1) * (n - 1)
            by_shape[(n, len(word))] = by_shape.get((n, len(word)), 0) + 1
            if min_different is None or different < min_different:
                min_different = different
                min_examples = [(n, word, different, minimum)]
            elif different == min_different and len(min_examples) < 5:
                min_examples.append((n, word, different, minimum))
            assert different >= minimum, (n, word, different, minimum)
            parents += 1
print('GENERALIZED_PAIR_AUDIT_PARENTS', parents)
print('GENERALIZED_PAIR_AUDIT_PAIRS', pairs)
print('GENERALIZED_PAIR_AUDIT_VIOLATIONS', len(violations))
print('GENERALIZED_PAIR_AUDIT_MIN_DIFFERENT', min_different)
print('GENERALIZED_PAIR_AUDIT_MIN_EXAMPLES', min_examples[:5])
print('GENERALIZED_PAIR_AUDIT_BY_SHAPE', dict(sorted(by_shape.items())))
assert parents == 72672
assert not violations
print('GENERALIZED_PAIR_AUDIT_PASS')
