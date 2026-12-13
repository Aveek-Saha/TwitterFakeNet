"""Count strictly time-ordered paths available to an early-audience temporal GNN."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path
import sys

from feasibility import observations


def support(sources, first):
    # Process all queries at time t before applying any shares timestamped t.
    # A story enters the queue at its first share. Users in its prefix are
    # selected offline, but their available histories stop strictly before t.
    events = []
    queries = defaultdict(list)
    for story, shares in first.items():
        ordered = sorted((ts, u) for u, ts in shares.items())
        events.extend((ts, story, u) for ts, u in ordered)
        if len(ordered) >= 5:
            queries[ordered[0][0]].append((story, ordered[:6]))
    events.sort()
    # Longest strictly chronological alternating walk ending at each node,
    # capped at 3. Each user-story pair occurs only once, so at depths 1-3
    # all these walks are simple paths (bipartite graph with no parallel edges).
    user_depth, story_depth = {}, {}
    history = defaultdict(dict)
    counts = defaultdict(Counter)
    for t, group in groupby(events, key=lambda e: e[0]):
        for story, prefix in queries.pop(t, []):
            five = prefix[:5]
            degrees = [user_depth.get(u, 0) for _, u in five]
            result = Counter(stories=1)
            for depth in (1, 2, 3):
                num = sum(d >= depth for d in degrees)
                result[f'one_depth{depth}'] = int(num >= 1)
                result[f'three_depth{depth}'] = int(num >= 3)
                result[f'all_depth{depth}'] = int(num == 5)
            result['tied_prefix'] = int(len({ts for ts, _ in five}) < 5 or
                                        (len(prefix) == 6 and prefix[4][0] == prefix[5][0]))
            # At least one dyad among the five shared a common earlier article.
            # Ignore ties in earlier shares and in the candidate pair's order.
            for (tx, x), (ty, y) in combinations(five, 2):
                hx, hy = history[x], history[y]
                common = hx.keys() & hy.keys()
                if common:
                    result['common_story'] = 1
                if tx == ty:
                    continue
                directions = Counter()
                for prev in common:
                    if hx[prev] == hy[prev]:
                        continue
                    direction = 'same' if hx[prev] < hy[prev] else 'reverse'
                    directions[direction] += 1
                    result[direction] = 1
                if max(directions.values(), default=0) >= 2:
                    result['repeated_order'] = 1
            if len(prefix) == 6:
                result['six_users'] = 1
                ts6, u6 = prefix[5]
                if ts6 > five[-1][0]:
                    result['strict_sixth'] = 1
                    if history[u6]:
                        result['returning_sixth'] = 1
                        if any(not history[u6].keys().isdisjoint(history[u]) for _,u in five):
                            result['linked_sixth'] = 1
            for key in ('all', sources[story]):
                counts[key].update(result)
        pending = []
        for _, story, user in group:
            pending.append((user, story, min(3, story_depth.get(story, 0)+1),
                            min(3, user_depth.get(user, 0)+1)))
        for u, s, ud, sd in pending:
            user_depth[u] = max(user_depth.get(u, 0), ud)
            story_depth[s] = max(story_depth.get(s, 0), sd)
            history[u][s] = t
    assert not queries
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archives', type=Path, required=True)
    parser.add_argument('--csv', type=Path, default=Path('../FakeNewsNet/dataset'))
    parser.add_argument('--zip', default='7z')
    groups = support(*observations(parser.parse_args()))
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['condition', *sorted(groups)])
    for key in sorted(groups['all']):
        out.writerow([key, *(groups[g][key] for g in sorted(groups))])
