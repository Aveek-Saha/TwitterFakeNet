"""Measure audience expansion after five distinct sharers. Only write aggregates."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from recovered_overlap import recovered

DAY = 86400
FIELDS = ('reached_five', 'boundary_tie', 'late_cutoff', 'too_little_history',
          'eligible', 'no_arrivals', 'only_newcomers', 'linked_only', 'outside_present',
          'five_known', 'outside_in_five', 'linked_users', 'outside_users', 'newcomers')


def outcomes(shares, past, end, hours):
    """All counts are story indicators except the last three account counts."""
    c = Counter(reached_five=1)
    cutoff = shares[4][0]
    if len(shares) > 5 and shares[5][0] == cutoff:
        c['boundary_tie'] = 1
        return c
    # Same follow-up eligibility at every horizon, even the shortest one.
    if cutoff + DAY > end:
        c['late_cutoff'] = 1
        return c
    histories = [past[u] for _, u in shares[:5] if past.get(u)]
    if len(histories) < 2:
        c['too_little_history'] = 1
        return c
    c['eligible'] = 1
    known = []
    for t, u in shares[5:]:
        if t > cutoff + hours * 3600:
            break
        if not past.get(u):
            c['newcomers'] += 1
            continue
        outside = all(past[u].isdisjoint(h) for h in histories)
        known.append((t, outside))
        c['outside_users' if outside else 'linked_users'] += 1
    if not known:
        c['only_newcomers' if c['newcomers'] else 'no_arrivals'] = 1
    else:
        c['outside_present' if c['outside_users'] else 'linked_only'] = 1
    # Fixed-volume diagnostic. Skip a tie across the fifth/sixth returning arrivals.
    if len(known) >= 5 and (len(known) == 5 or known[4][0] < known[5][0]):
        c['five_known'] = 1
        c['outside_in_five'] = int(any(outside for _, outside in known[:5]))
    return c


def audit(labels, first, horizons=(1, 6, 24), comparisons=None):
    events = sorted((ts, uid, s) for s, users in first.items() for uid, ts in users.items())
    ends = {}
    for ts, _, s in events:
        ends[labels[s].split('_')[0]] = ts
    queries = sorted((min(users.values()), s) for s, users in first.items() if len(users) >= 5)
    past = defaultdict(set)
    totals = defaultdict(Counter)
    pos = 0
    for start, s in queries:
        while pos < len(events) and events[pos][0] < start:
            _, uid, story = events[pos]
            past[uid].add(story)
            pos += 1
        shares = sorted((ts, uid) for uid, ts in first[s].items())
        src, label = labels[s].split('_')
        year = datetime.fromtimestamp(shares[4][0], timezone.utc).year
        period = str(year) if year >= 2017 else 'through_2016'
        for hours in horizons:
            c = outcomes(shares, past, ends[src], hours)
            if comparisons is not None and hours == 24 and c['eligible']:
                sizes = [len(past.get(u, ())) for _, u in shares[:5]]
                comparisons.append(dict(source=src, label=label,
                                        month=datetime.fromtimestamp(start, timezone.utc).strftime('%Y-%m'),
                                        returning=sum(bool(x) for x in sizes),
                                        activity=sum(sizes).bit_length(),
                                        breadth=len(set().union(*(past.get(u, ()) for _, u in shares[:5]))).bit_length(),
                                        outside_present=c['outside_present'], five_known=c['five_known'],
                                        outside_in_five=c['outside_in_five']))
            for group in [(src, label, period), (src, label, 'all'), (src, 'all', 'all'),
                          ('all', 'all', 'all')]:
                totals[hours, *group].update(c)
    return totals, ends


def rates(records, target, strata):
    """Average within-cell rates with equal weights across labels in each cell."""
    groups = defaultdict(lambda: {'fake': [], 'real': []})
    for row in records:
        if target != 'outside_present' and not row['five_known']:
            continue
        field = 'outside_present' if target == 'outside_if_five' else target
        groups[tuple(row[k] for k in strata)][row['label']].append(row[field])
    shared = [g for g in groups.values() if g['fake'] and g['real']]
    weights = [min(len(g['fake']), len(g['real'])) for g in shared]
    n = sum(len(g['fake']) + len(g['real']) for g in shared)
    if not weights:
        return 0, 0, 0, None, None
    means = [sum(w * sum(g[k]) / len(g[k]) for g, w in zip(shared, weights)) / sum(weights)
             for k in ('fake', 'real')]
    return len(shared), n, sum(weights), *(round(100 * m, 2) for m in means)


def report(labels, first):
    comparisons = []
    totals, ends = audit(labels, first, comparisons=comparisons)
    with open('audience_rates.csv', 'w') as f:
        rates_out = csv.writer(f, lineterminator='\n')
        rates_out.writerow(['source', 'target', 'strata', 'shared_strata', 'stories', 'sum_min_cell',
                            'fake_pct', 'real_pct'])
        for source in sorted(ends):
            sample = [r for r in comparisons if r['source'] == source]
            for target in ('outside_present', 'outside_if_five', 'outside_in_five'):
                for attrs in [(), ('returning',), ('returning', 'month'),
                              ('returning', 'month', 'activity'), ('returning', 'month', 'breadth')]:
                    rates_out.writerow([source, target, '+'.join(attrs) or 'none',
                                        *rates(sample, target, attrs)])
    for src, end in sorted(ends.items()):
        print(src, 'last observed event', datetime.fromtimestamp(end, timezone.utc), file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['hours', 'source', 'label', 'cutoff_period', *FIELDS])
    for key, counts in sorted(totals.items()):
        writer.writerow([*key, *(counts[field] for field in FIELDS)])


if __name__ == '__main__':
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else '../FakeNewsNet/dataset')
    report(*recovered(folder)[:2])
