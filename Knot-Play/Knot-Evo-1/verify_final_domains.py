from final_braid_lib import components, reduce_closure, enumerate_fixed_parents
import json
import os


def load(path):
    with open(path) as f:
        summary = json.load(f)
    rp = path + '.records.jsonl'
    if os.path.exists(rp):
        with open(rp) as f:
            records = [json.loads(line) for line in f]
    else:
        records = []
    return summary, records


def check_records(n, records):
    for r in records:
        assert r['status'] == 'witness', r
        assert not r.get('errors'), r
        p = r['parent']
        assert r['parent_n'] == n
        assert components(p, n) == 1
        rw, rn = reduce_closure(p, n)
        assert rn == n and list(rw) == p
        w = r['witness']
        cut, i, sign = w['cut'], w['i'], w['sign']
        assert 0 <= cut <= len(p) and 1 <= i < n and sign in (-1, 1)
        raw = p[:cut] + [sign*i, sign*i] + p[cut:]
        assert raw == w['raw']
        cw, cn = reduce_closure(raw, n)
        assert cn == w['reduced_n'] and list(cw) == w['reduced']
        assert components(cw, cn) == 1


# Combined B3 domain: cumulative through 8 plus exact length 10.
s3a, r3a = load('/home/user/b3_l8.json')
s3b, r3b = load('/home/user/b3_l10.json')
check_records(3, r3a)
check_records(3, r3b)
parents3, lengths3 = enumerate_fixed_parents(3, 10)
records3 = r3a + r3b
words3 = [r['parent'] for r in records3]
assert len(words3) == len(set(map(tuple, words3))) == len(parents3)
assert sorted(words3, key=lambda w: (len(w), w)) == parents3
print('B3_COMBINED_DOMAIN_PASS', len(parents3), lengths3)
print('B3_BATCHES', len(r3a), len(r3b))
print('B3_CHILD_WORK', sum(r['children_tested'] for r in records3),
      'SAME_BEFORE_WITNESS', sum(len(r.get('same_before_witness', [])) for r in records3),
      'DIFFERENT_WITNESSES', sum(1 for r in records3))

# Combined B4 domain: exact lengths 5, 6, and 7.
s4a, r4a = load('/home/user/b4_l5.json')
s4b, r4b = load('/home/user/b4_l6.json')
s4c, r4c = load('/home/user/b4_l7.json')
check_records(4, r4a)
check_records(4, r4b)
check_records(4, r4c)
parents4, lengths4 = enumerate_fixed_parents(4, 7)
records4 = r4a + r4b + r4c
words4 = [r['parent'] for r in records4]
assert len(words4) == len(set(map(tuple, words4))) == len(parents4)
assert sorted(words4, key=lambda w: (len(w), w)) == parents4
print('B4_COMBINED_DOMAIN_PASS', len(parents4), lengths4)
print('B4_BATCHES', len(r4a), len(r4b), len(r4c))
print('B4_CHILD_WORK', sum(r['children_tested'] for r in records4),
      'SAME_BEFORE_WITNESS', sum(len(r.get('same_before_witness', [])) for r in records4),
      'DIFFERENT_WITNESSES', sum(1 for r in records4))

# Exact-length inventory for the report.
for n, max_len in [(3, 10), (4, 7)]:
    parents, _ = enumerate_fixed_parents(n, max_len)
    by_length = {k: sum(len(w) == k for w in parents) for k in range(max_len + 1)}
    print('EXACT_INVENTORY', n, by_length)

# Every sidecar must be empty or absent; every record must be a witness.
for path in ['/home/user/b3_l8.json', '/home/user/b3_l10.json',
             '/home/user/b4_l5.json', '/home/user/b4_l6.json', '/home/user/b4_l7.json']:
    summary, records = load(path)
    assert summary['complete'] is True
    assert summary['flat'] == 0 and summary['error'] == 0 and summary['incomplete'] == 0
    assert len(records) == summary['selected_parent_count']
    for sidecar in (path + '.flat.jsonl', path + '.errors.jsonl'):
        assert not os.path.exists(sidecar) or os.path.getsize(sidecar) == 0
    print('BATCH_AUDIT_PASS', os.path.basename(path), len(records))
print('DOMAIN_AUDIT_PASS')
