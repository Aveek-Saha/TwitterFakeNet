"""Retrospective follow ties for distinct story-account arrivals in the pilot."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np

from audience import DAY
from build import ROOT, outside_repo
from follow_graph import read_graph
from score import paired
from screen import PRIVATE


def arrivals(screen,stories):
    with duckdb.connect() as db:
        for name in ('shares','outcomes'):
            db.read_parquet(str(screen/(name+'.parquet'))).create_view(name)
        events = db.execute('SELECT ts,user_id,article_id FROM shares ORDER BY ts,user_id').fetchnumpy()
        queries = db.execute("""SELECT article_id,start_ts,cutoff,linked_users,outside_users,newcomers
            FROM outcomes WHERE hours=24 AND eligible=1 ORDER BY start_ts""").fetchall()
    by_story = defaultdict(list)
    for t,u,s in zip(events['ts'],events['user_id'],events['article_id']):
        if s in stories:
            by_story[s].append((int(t),int(u)))
    past = defaultdict(set)
    pos = 0
    seen = set()
    for story,start,cut,*totals in queries:
        if story not in stories:
            continue
        seen.add(story)
        while pos<len(events['ts']) and events['ts'][pos]<start:
            past[int(events['user_id'][pos])].add(events['article_id'][pos])
            pos += 1
        shares = by_story[story]
        early = tuple(u for _,u in shares[:5])
        if start!=shares[0][0] or cut!=shares[4][0]:
            raise ValueError('Misaligned share times')
        check = [0,0,0]
        for t,u in shares[5:]:
            if t>cut+DAY:
                break
            kind = 2 if u not in past else int(all(past[u].isdisjoint(past.get(v,())) for v in early))
            check[kind] += 1
            yield ('linked','outside','newcomer')[kind],story,early,u
        if check!=totals:
            raise ValueError('Inconsistent arrival classification')
    if seen!=stories:
        raise ValueError('Missing test stories')


def study(folder,screen,runs):
    nodes,a,_,listed = read_graph(folder)
    pos = {int(uid):i for i,uid in enumerate(nodes)}
    def has_list(i):
        return i<len(listed) and listed[i]>0

    def follows(i,j):
        if not has_list(i):
            return False
        row = a.indices[a.indptr[i]:a.indptr[i+1]]
        k = row.searchsorted(j)
        return k<len(row) and row[k]==j

    months,cutoffs = {},{}
    for fold in (0,1):
        with np.load(runs/f'unique-expansion-{fold}.npz') as f:
            for story,t in zip(f['ids'],f['cutoff']):
                cutoffs[story] = t
                months[story] = datetime.fromtimestamp(int(t),timezone.utc).month
    print('Stories',len(months))
    counts = defaultdict(Counter)
    groups = defaultdict(list)
    diffs = defaultdict(list)
    users = defaultdict(Counter)
    connected = defaultdict(Counter)
    stories = defaultdict(set)
    for kind,story,early,u in arrivals(screen,set(months)):
        c = counts[kind]
        c['total'] += 1
        i = pos[u]
        js = tuple(pos[v] for v in early)
        if any(map(has_list,js)):
            c['early_covered'] += 1
            c['early_to_arrival'] += int(any(follows(j,i) for j in js))
        if has_list(i):
            groups[kind,months[story]].append((i,js,story))
            users[kind][i] += 1
            if any(follows(i,j) for j in js):
                connected[kind][i] += 1
                stories[kind].add(story)
            c['covered'] += 1
            c['arrival_to_early'] += int(any(follows(i,j) for j in js))
    # Compare each covered arrival with every other eligible story in the same
    # month and class, weighted by covered arrivals. Exclude the account's own
    # early appearances. Repeated early accounts count only once per story.
    for (kind,_),rows in groups.items():
        weight = Counter(story for _,_,story in rows)
        first = {story:js for _,js,story in rows}
        candidates = np.asarray(list(first.values()))
        weights = np.asarray(list(weight.values()))
        cache = {}
        for i,js,story in rows:
            if i not in cache:
                allowed = ~(candidates==i).any(1)
                row = a.indices[a.indptr[i]:a.indptr[i+1]]
                linked = np.isin(candidates,row,kind='sort').any(1)
                cache[i] = int(weights[allowed].sum()),int(weights[allowed & linked].sum())
            total,hits = cache[i]
            actual = int(any(follows(i,j) for j in js))
            denom = total-weight[story]
            if denom:
                counts[kind]['observed_matched'] += actual
                expected = (hits-actual*weight[story])/denom
                counts[kind]['expected_matches'] += expected
                diffs[kind].append((actual-expected,cutoffs[story]))
                counts[kind]['matched'] += 1
    aggregate = {}
    for kind,c in counts.items():
        print(kind,dict(c))
        d,ts = zip(*diffs[kind])
        if c['matched']!=c['covered']:
            raise ValueError('Missing comparison stories')
        interval = paired(np.array(d),np.array(ts))
        print('Difference with weekly interval, holding comparison rates fixed',interval)
        aggregate[kind] = dict(total=c['total'],covered=c['covered'],hits=c['arrival_to_early'],
                               expected=round(c['expected_matches']/c['matched'],6),interval=interval)
        print('Distinct accounts, connected, stories with a link, max hits per account, equal-account rate',
              len(users[kind]),len(connected[kind]),len(stories[kind]),max(connected[kind].values(),default=0),
              np.mean([connected[kind][i]/n for i,n in users[kind].items()]))

    return aggregate


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=PRIVATE/'following-v1')
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1'/'unique')
    p.add_argument('--runs',type=Path,default=PRIVATE/'network-v1')
    p.add_argument('--publish',action='store_true')
    args = p.parse_args()
    results = study(outside_repo(args.folder),outside_repo(args.screen),outside_repo(args.runs))
    if args.publish:
        (ROOT/'web/arrivals.js').write_text('// Aggregate counts from research/arrival_links.py\nexport default '+
                                            json.dumps(results,allow_nan=False,indent=2)+';\n')
