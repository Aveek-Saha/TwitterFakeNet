"""Compare prior overlap within strata of observed sharing opportunity."""
import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

from feasibility import observations


def host(url):
    try:
        name = urlsplit(url if '://' in url else '//' + url.lstrip('/')).hostname
        return (name or '').lower().removeprefix('www.')
    except ValueError:
        return ''


def rows(sources, first, domains):
    """Freeze the historical graph before each article's first observation."""
    events = sorted((ts, u, a) for a, shares in first.items() for u, ts in shares.items())
    candidates = sorted((min(shares.values()), a) for a, shares in first.items()
                        if len(shares) >= 5)
    past = defaultdict(set)
    pos = 0
    for t, a in candidates:
        while pos < len(events) and events[pos][0] < t:
            _, user, story = events[pos]
            past[user].add(story)
            pos += 1
        prefix = sorted((ts, u) for u, ts in first[a].items())[:6]
        tied = len({ts for ts, _ in prefix}) < len(prefix)
        histories = [past[u] for _, u in prefix[:5]]
        overlap = any(not x.isdisjoint(y) for x, y in combinations(histories, 2))
        dt = datetime.fromtimestamp(t, timezone.utc)
        source, label = sources[a].split('_')
        yield dict(source=source, fake=int(label == 'fake'), overlap=int(overlap),
                   tied=tied, month=dt.strftime('%Y-%m'), host=domains[a],
                   returning=sum(bool(x) for x in histories),
                   activity=sum(map(len, histories)).bit_length())


def contrast(records, attrs):
    """Within-stratum prevalence difference, weighted by smaller group size."""
    strata = defaultdict(lambda: [[], []])
    for r in records:
        if 'host' in attrs and not r['host']:
            continue
        strata[tuple(r[k] for k in attrs)][r['overlap']].append(r['fake'])
    eligible = [v for v in strata.values() if all(v)]
    weight = no = yes = 0
    for a, b in eligible:
        w = min(len(a), len(b))
        weight += w
        no += w * sum(a) / len(a)
        yes += w * sum(b) / len(b)
    rates = [round(100 * x / weight, 2) if weight else None for x in (yes, no, yes - no)]
    return len(eligible), sum(len(a) + len(b) for a, b in eligible), weight, *rates


def report(data):
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['source', 'sample', 'strata', 'n_input', 'shared_strata',
                     'n_in_shared_strata', 'sum_min_cell', 'overlap_fake_pct',
                     'no_overlap_fake_pct', 'gap_pp'])
    groups = [(), ('returning',), ('month', 'returning'), ('month', 'returning', 'activity'),
              ('host',), ('host', 'month', 'returning'), ('host', 'month', 'returning', 'activity')]
    for src in ['gossipcop', 'politifact']:
        full = [r for r in data if r['source'] == src]
        possible = [r for r in full if r['returning'] >= 2]
        for sample, sub in [('all', full), ('at_least_two_returning', possible),
                            ('two_returning_or_more_no_ties', [r for r in possible if not r['tied']])]:
            for attrs in groups:
                writer.writerow([src, sample, '+'.join(attrs) or 'none', len(sub),
                                 *contrast(sub, attrs)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archives', type=Path, required=True)
    parser.add_argument('--csv', type=Path, default=Path('../FakeNewsNet/dataset'))
    parser.add_argument('--zip', default='7z')
    args = parser.parse_args()
    domains = {}
    for src in ('politifact', 'gossipcop'):
        for veracity in ('fake', 'real'):
            with (args.csv / f'{src}_{veracity}.csv').open(encoding='utf-8', newline='') as f:
                for record in csv.DictReader(f):
                    domains[record['id']] = host(record['news_url'])
    report(list(rows(*observations(args), domains)))
