"""Audit indexed mirror events against the local catalog and two local scrapes.

Run from the private recovery directory. No text or profiles enter the output.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

csv.field_size_limit(100_000_000)


def clock(tid):
    """Approximate creation second. Exclude small, potentially pre-Snowflake IDs."""
    if tid < 10**12:
        return None
    return ((tid >> 22) + 1288834974657) // 1000


def catalog(folder):
    labels, index = {}, {}
    for fname in sorted(folder.glob('*.csv')):
        if fname.stem not in {'gossipcop_real', 'gossipcop_fake', 'politifact_real', 'politifact_fake'}:
            continue
        with fname.open(encoding='utf8', newline='') as fp:
            for r in csv.DictReader(fp):
                sid = r['id']
                labels[sid] = fname.stem if sid not in labels else None
                for word in r['tweet_ids'].split('\t'):
                    if word.isdigit():
                        tid = int(word)
                        index[tid] = sid if tid not in index else None
    assert len(index) == 1949026, 'Expected the original four reference files'
    return labels, index


def temporal_check(tid, ts):
    expected = clock(tid)
    return expected is None or abs(ts - expected) <= 2


def earlier(events, index, labels):
    first = defaultdict(dict)
    for tid, (uid, ts) in events.items():
        sid = index.get(tid)
        if sid and labels[sid]:
            first[sid][uid] = min(first[sid].get(uid, ts), ts)
    return first


def describe(first):
    return dict(stories=len(first), users=len({u for hist in first.values() for u in hist}),
                pairs=sum(map(len, first.values())), five=sum(len(v) >= 5 for v in first.values()))


def run(folder):
    labels, index = catalog(folder)
    local, local_rt = {}, {}
    for f in ['FakeNewsNet.tsv', 'fakenewsnet_dataset.tsv']:
        with open(f) as stream:
            for line in stream:
                root, tid, uid, ts = map(int, line.split())
                if tid == root:
                    local[tid] = (uid, ts)
                else:
                    local_rt[tid] = (root, uid, ts)
    assert (len(local), len(local_rt)) == (1554892, 528651)
    print('Local', len(local), len(local_rt))
    missing = index.keys() - local.keys()
    print('Missing with approximate time', sum(clock(i) is not None for i in missing), 'of', len(missing))
    print('Local clock check', Counter('legacy' if not clock(i) else
          'exact' if clock(i) == t else 'within2' if temporal_check(i, t) else 'outside2'
          for i, (_, t) in local.items()))
    mirror, rt, replies = {}, {}, {}
    event_types = {'t': mirror, 'r': rt, 'c': replies}
    diagnostics = Counter()
    with open('mirror.tsv') as stream:
        for line in stream:
            code, sid, *fields = line.split()
            root, tid, uid, ts = map(int, fields)
            dest = event_types[code]
            if index.get(root) and index[root] != sid:
                raise ValueError('Mirror/catalog story mismatch')
            if not index.get(root):
                diagnostics[code + '_ambiguous_or_absent_rows'] += 1
            item = (uid, ts) if code == 't' else (root, uid, ts)
            if tid in dest and dest[tid] != item:
                diagnostics[code + '_conflicting_rows'] += 1
                dest[tid] = None
            else:
                dest[tid] = item
    print('Mirror diagnostics', diagnostics)
    print('Mirror originals', len(mirror), 'outside catalog', len(mirror.keys() - index.keys()))
    print('Mirror matched local', Counter('same' if local[i] == v else 'author' if not v or local[i][0] != v[0]
          else 'timestamp' for i, v in mirror.items() if i in local))
    print('Mirror new catalog tweets', len(mirror.keys() & missing))
    print('Mirror retweets', len(rt), 'overlap', len(rt.keys() & local_rt.keys()),
          'different', sum(v != local_rt[i] for i, v in rt.items() if i in local_rt))
    print('Mirror replies', len(replies), 'distinct from all original IDs and retweets',
          len(replies.keys() - index.keys() - rt.keys() - local_rt.keys()))
    decor = {}
    dc = Counter()
    for path in Path('data/social_context_raw').glob('*_raw.csv'):
        with path.open() as f:
            for r in csv.DictReader(f):
                tid, uid = int(r['tid']), int(r['uid'])
                if index.get(tid) != r['sid']:
                    dc['ambiguous_or_wrong_story_rows'] += 1
                    continue
                if tid in decor and decor[tid] != uid:
                    decor[tid] = None
                else:
                    decor[tid] = uid
    assert decor
    print('DECOR unambiguous matches', len(decor), dc,
          'local user disagreement', sum(v != local[i][0] for i, v in decor.items() if i in local),
          'new beyond local', len(decor.keys() & missing),
          'new beyond mirror too', len((decor.keys() & missing) - mirror.keys()))
    with open('missing_ids.txt', 'w') as out:
        for tid in sorted(missing - mirror.keys()):
            print(tid, file=out)
    combined = local.copy()
    added = Counter()
    by_label = Counter()
    with open('candidate_originals.tsv', 'w') as out:
        print('source', 'article_id', 'tweet_id', 'user_id', 'unix_seconds', sep='\t', file=out)
        for tid in sorted((mirror.keys() | decor.keys()) & missing):
            sid = index[tid]
            if not sid or not labels[sid]:
                added['ambiguous'] += 1
                continue
            if tid in mirror:
                if not mirror[tid] or (tid in decor and mirror[tid][0] != decor[tid]):
                    added['conflict'] += 1
                    continue
                uid, ts = mirror[tid]
                src = 'mirror'
            else:
                uid, ts = decor[tid], clock(tid)
                src = 'decor_id_time'
            if not uid or not ts or not temporal_check(tid, ts):
                added['unverified'] += 1
                continue
            combined[tid] = (uid, ts)
            print(src, sid, tid, uid, ts, sep='\t', file=out)
            added[src] += 1
            by_label[labels[sid]] += 1
    print('Candidate originals', added, by_label)
    for code, data in [('r', rt), ('c', replies)]:
        ok = Counter()
        with open('candidate_' + code + '.tsv', 'w') as out:
            print('article_id', 'catalog_tweet_id', 'event_id', 'user_id', 'unix_seconds', sep='\t', file=out)
            for i, v in data.items():
                if not v or i in local_rt or i in index or (code == 'c' and i in rt):
                    continue
                root, uid, ts = v
                sid = index.get(root)
                if sid and labels[sid] and root in combined and uid and ts >= combined[root][1] and temporal_check(i, ts):
                    print(sid, root, i, uid, ts, sep='\t', file=out)
                    ok[labels[sid]] += 1
        print('Candidate', code, sum(ok.values()), ok)
    del rt, replies, local_rt, decor, mirror
    first, new = earlier(local, index, labels), earlier(combined, index, labels)
    print('Before', describe(first), 'after', describe(new))
    for name in ('gossipcop', 'politifact'):
        ids = [s for s in first if s.startswith(name) and len(first[s]) >= 5]
        def prefix(m):
            return sorted((ts, u) for u, ts in m.items())[:5]
        old = {s: prefix(first[s]) for s in ids}
        revised = {s: prefix(new[s]) for s in ids}
        print(name, 'old eligible', len(ids), 'new eligible',
              sum(s.startswith(name) and len(m) >= 5 for s, m in new.items()),
              'earlier start', sum(revised[s][0][0] < old[s][0][0] for s in ids),
              'different early set', sum({u for t, u in old[s]} != {u for t, u in revised[s]} for s in ids))


if __name__ == '__main__':
    run(Path(sys.argv[1] if len(sys.argv) > 1 else '../FakeNewsNet/dataset'))
