"""Sample frozen histories for the fifth-share pilot. No text or verdict inputs."""
import argparse
import os
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations
from math import cos, log1p, pi, sin
from pathlib import Path

import duckdb
import numpy as np

from build import outside_repo
from screen import PRIVATE

FANOUT, PEERS = 6, 4
DAY = 86400


def before(events, ts):
    # All events in the same second are concurrent.
    return bisect_left(events, (ts,))


def query(sid, users, stories):
    first = stories[sid][:5]
    origin, cutoff = first[0][0], first[4][0]
    clock = datetime.fromtimestamp(cutoff, timezone.utc)
    prefix = [log1p(t2-t1) for (t1, _), (t2, _) in zip(first, first[1:])]
    prefix.extend([log1p(cutoff-origin), (cutoff-1483228800)/(365*DAY)])
    for phase in (clock.weekday()/7, clock.hour/24, (clock.month-1)/12):
        prefix.extend([cos(2*pi*phase), sin(2*pi*phase)])
    histories = []
    # Each edge contains a validity flag, article size and age. The final
    # axis of each peer message is validity, prior account degree and age.
    edge = np.zeros((2, 5, FANOUT, 3), dtype='f')
    peer = np.zeros((2, 5, FANOUT, PEERS, 3), dtype='f')
    personal = []
    for i, (_, uid) in enumerate(first):
        hist = users[uid][:before(users[uid], origin)]
        histories.append({s for t, s in hist})
        personal.append([log1p(len(hist)), log1p(origin-hist[-1][0]) if hist else 0])
        for j, (stamp, old) in enumerate(reversed(hist[-FANOUT:])):
            shares = stories[old]
            # 0 = static snapshot, 1 = time-respecting path. For snapshot
            # paths explicitly skip the query user's own historical edge.
            for mode, end in enumerate((origin, stamp)):
                n = before(shares, end)
                edge[mode,i,j] = [1, log1p(n - int(mode == 0)), log1p(origin-stamp)]
                k = 0
                for idx in range(n-1, -1, -1):
                    t, other = shares[idx]
                    if other == uid:
                        continue
                    degree = before(users[other], t if mode else origin)
                    peer[mode,i,j,k] = [1, log1p(degree), log1p(end-t)]
                    k += 1
                    if k == PEERS:
                        break
    union = set().union(*histories)
    overlap = [len(a & b) for a, b in combinations(histories, 2)]
    size = [before(stories[s], origin) for s in union]
    graph = [log1p(len(union)), log1p(sum(overlap)), max(overlap, default=0),
             sum(x>0 for x in overlap), log1p(sum(size)), log1p(max(size, default=0)),
             log1p(sum(size)/max(len(size), 1))]
    return prefix, personal, graph, edge, peer


def extract(folder):
    folder = outside_repo(folder)
    dest = folder/'features.npz'
    if dest.exists():
        raise FileExistsError(dest)
    users, stories = defaultdict(list), defaultdict(list)
    with duckdb.connect() as db:
        db.read_parquet(str(folder/'shares.parquet')).create_view('shares')
        db.read_parquet(str(folder/'outcomes.parquet')).create_view('outcomes')
        # Deterministic tie-breaking within a time bucket for bounded fanout.
        stream = db.execute('SELECT ts,user_id,article_id FROM shares ORDER BY ts,user_id,article_id')
        keys = {}
        while batch := stream.fetchmany(50000):
            for ts, uid, sid in batch:
                sid = keys.setdefault(sid, sid)
                users[uid].append((ts, sid))
                stories[sid].append((ts, uid))
        ids = [s for s, in db.execute("""SELECT article_id FROM outcomes
                    WHERE hours=24 AND boundary_tie=0 ORDER BY cutoff,article_id""").fetchall()]
    features = [query(sid, users, stories) for sid in ids]
    arrays = {k: np.asarray(v, dtype='f') for k, v in
              zip(['prefix','personal','graph','edge','peer'], zip(*features))}
    arrays['graph'][:,2] = np.log1p(arrays['graph'][:,2])
    np.savez(dest, ids=ids, **arrays)
    print(folder.name, len(ids), 'queries', flush=True)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen', type=Path, default=PRIVATE/'screen-v1')
    args = p.parse_args()
    for name in ('unique', 'lexical'):
        extract(args.screen/name)
