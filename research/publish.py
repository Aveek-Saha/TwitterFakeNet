"""Publish only fixed aggregate summaries for the static explorer."""
import argparse
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

import duckdb

from build import ROOT, outside_repo

RELATIONS = ('original', 'retweet', 'reply')
VERDICTS = ('real', 'fake')
SOURCES = ('all', 'gossipcop', 'politifact')


def network(db):
    # A node represents a group of stories with one URL host and verdict.
    rows = db.execute("""
        SELECT host,verdict,count(*) AS n FROM selection
        WHERE regexp_full_match(host, '[a-z0-9.-]+') AND length(host)<=45
        GROUP BY host,verdict HAVING n>=5 ORDER BY n DESC,host,verdict LIMIT 105
    """).fetchall()
    ids = {(h, v): i for i, (h, v, _) in enumerate(rows)}
    users = [set() for _ in rows]
    for h, v, uid in db.execute("""
        SELECT DISTINCT host,verdict,user_id FROM shares JOIN selection USING(article_id)
    """).fetchall():
        if (h, v) in ids:
            users[ids[h, v]].add(uid)
    pairs = [[] for _ in rows]
    for i, j in combinations(range(len(rows)), 2):
        n = len(users[i] & users[j])
        if n >= 5:
            score = n / (len(users[i]) + len(users[j]) - n)
            pairs[i].append((score, j, n))
            pairs[j].append((score, i, n))
    edges = {(min(i, j), max(i, j), n) for i, group in enumerate(pairs)
             for _, j, n in sorted(group, reverse=True)[:5]}
    return {'nodes': [[h, v, n, len(users[i])] for i, (h, v, n) in enumerate(rows)],
            'links': sorted(edges)}


def extract(db, src):
    db.execute("CREATE OR REPLACE TEMP TABLE selection AS SELECT * FROM articles WHERE ?='all' OR source=?",
               [src, src])
    totals = db.execute("""
        SELECT count(*) AS events, count(DISTINCT user_id) AS actors
        FROM events JOIN selection USING(article_id)
    """).fetchone()
    stories = db.execute("SELECT count(*), count(*) FILTER(verdict='fake') FROM selection").fetchone()
    shares = db.execute("""SELECT count(*), count(DISTINCT user_id) FROM shares
                           JOIN selection USING(article_id)""").fetchone()
    monthly = Counter()
    for month, kind, n in db.execute("""
        SELECT strftime(epoch_ms(ts * 1000), '%Y-%m'), kind, count(*)
        FROM events JOIN selection USING(article_id) GROUP BY 1,2
    """).fetchall():
        monthly[month, kind] = n
    timeline = [[monthly[f'{year}-{month:02d}', k] for k in RELATIONS]
                for year in range(2007, 2023) for month in range(1, 13)]
    if sum(map(sum, timeline)) != totals[0]:
        raise ValueError('Events outside chart window')
    audience = db.execute("""
        SELECT hours,verdict,sum(eligible),sum(no_arrivals),sum(only_newcomers),
               sum(linked_only),sum(outside_present)
        FROM outcomes JOIN selection USING(article_id) GROUP BY hours,verdict ORDER BY hours,verdict
    """).fetchall()
    for _, _, n, *classes in audience:
        if sum(classes) != n:
            raise ValueError('Audience counts do not partition cohort')
    buckets = db.execute("""
        WITH counts AS (SELECT user_id,count(*) AS n FROM shares JOIN selection USING(article_id)
                        GROUP BY user_id)
        SELECT count(*) FILTER(n=1), count(*) FILTER(n=2), count(*) FILTER(n BETWEEN 3 AND 5),
          count(*) FILTER(n BETWEEN 6 AND 10), count(*) FILTER(n BETWEEN 11 AND 50),
          count(*) FILTER(n>50) FROM counts
    """).fetchone()
    return dict(stories=stories[0], fake=stories[1], people=totals[1], events=totals[0],
                pairs=shares[0], sharers=shares[1], activity=timeline,
                reach=audience, groups=buckets, graph=network(db))


def validate(obj):
    # Fail closed on identifiers, paths, unexpected strings or high-precision numbers.
    if isinstance(obj, dict):
        for v in obj.values():
            validate(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            validate(v)
    elif isinstance(obj, str):
        if obj not in VERDICTS and not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', obj):
            raise ValueError('Unexpected text in visualization')
    elif not (type(obj) is int and 0 <= obj < 10_000_000):
        raise ValueError('Unexpected value in visualization')


def summaries(folder):
    with duckdb.connect(config={'threads':4}) as db:
        for name in ('articles', 'events', 'shares', 'outcomes'):
            db.read_parquet(str(outside_repo(folder) / f'{name}.parquet')).create_view(name)
        result = {key: extract(db, key) for key in SOURCES}
    validate(result)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--graph', type=Path, default=ROOT.parent / 'TwitterFakeNet-private/graph-v1')
    data = summaries(p.parse_args().graph)
    for key, d in data.items():
        print(key, d['stories'], d['events'], d['people'], d['groups'], len(d['graph']['nodes']),
              len(d['graph']['links']), d['reach'])
    (ROOT / 'web' / 'summary.js').write_text('// Generated by research/publish.py. Aggregate counts only.\n'
                                               + 'const summary = ' + json.dumps(data, separators=(',', ':')) + ';\n')
