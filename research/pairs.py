"""Construct directed co-sharing relations between the five query accounts."""
import argparse
import os
from pathlib import Path

import duckdb
import numpy as np

from build import outside_repo
from neighborhoods import DAY
from screen import PRIVATE

COHORTS = ('unique', 'lexical', 'removed')
CHANNELS = ('both_known', 'log_count', 'cosine', 'rarity', 'recent', 'age', 'synchrony', 'lead')
I, J = np.triu_indices(5, 1)


def relations(times, popularity, origin):
    """times[i,s] is the first share second, or zero. Only use strict history."""
    present = (times > 0) & (times < origin)
    degree = present.sum(1)
    # Select only articles with at least two early sharers before this query.
    shared = present.sum(0) >= 2
    t = times[:,shared]
    valid = present[:,shared]
    pop = popularity[shared]
    result = np.zeros((5, 5, len(CHANNELS)), dtype='f')
    for i,j in zip(I,J):
        if not degree[i] or not degree[j]:
            continue
        mask = valid[i] & valid[j]
        n = mask.sum()
        result[i,j,0] = result[j,i,0] = 1
        if not n:
            continue
        a,b = t[i,mask],t[j,mask]
        age = origin - np.maximum(a,b)
        direction = np.sign(b-a).mean()
        values = (1, np.log1p(n)/10, n/np.sqrt(degree[i]*degree[j]),
                  (1/np.sqrt(pop[mask])).mean(), (age <= 30*DAY).mean(),
                  np.log1p(age.min())/20, (abs(b-a) <= 3600).mean(), direction)
        result[i,j] = result[j,i] = values
        result[j,i,-1] = -direction
    return result


def build(folder):
    folder = outside_repo(folder)
    path = folder/'pairs.npz'
    if path.exists():
        raise FileExistsError(path)
    with duckdb.connect() as db:
        for key in ('shares','outcomes'):
            db.read_parquet(str(folder/f'{key}.parquet')).create_view(key)
        # Dense columns for stories, rows for accounts appearing in a query.
        db.execute("""
          CREATE TEMP TABLE ranked AS
          SELECT *, dense_rank() OVER (ORDER BY article_id)-1 AS col_id,
                 row_number() OVER (PARTITION BY article_id ORDER BY ts,user_id) AS pos
          FROM shares;
          CREATE TEMP TABLE accounts AS
          SELECT user_id,row_number() OVER (ORDER BY user_id)-1 AS row_id FROM
          (SELECT DISTINCT user_id FROM ranked WHERE pos<=5);
        """)
        events = db.execute("""SELECT ts,col_id,coalesce(row_id,-1) AS idx
              FROM ranked LEFT JOIN accounts USING(user_id) ORDER BY ts""").fetchnumpy()
        queries = db.execute("""SELECT article_id,start_ts,list(row_id ORDER BY pos)
              FROM ranked JOIN accounts USING(user_id) JOIN outcomes USING(article_id)
              WHERE hours=24 AND boundary_tie=0 AND pos<=5
              GROUP BY article_id,start_ts,cutoff ORDER BY cutoff,article_id""").fetchall()
    rows,cols,ts = (events[k] for k in ('idx','col_id','ts'))
    if ts.max() > np.iinfo('int32').max or ts.min() <= 0:
        raise ValueError('Expected positive Unix seconds fitting int32')
    times = np.zeros((rows.max()+1, cols.max()+1),dtype='i')
    known = rows>=0
    times[rows[known],cols[known]] = ts[known]
    popularity = np.zeros(times.shape[1],dtype='i')
    data = np.empty((len(queries),5,5,len(CHANNELS)),dtype='f')
    pos = 0
    for q in sorted(range(len(queries)), key=lambda k:queries[k][1]):
        _,origin,accounts = queries[q]
        stop = ts.searchsorted(origin,side='left')
        np.add.at(popularity,cols[pos:stop],1)
        pos = stop
        data[q] = relations(times[accounts],popularity,origin)
    ids = [q[0] for q in queries]
    # Cross-check the independent pilot computation of total historical overlap.
    with np.load(folder/'features.npz') as old:
        if not np.array_equal(old['ids'],ids):
            raise ValueError('Query order mismatch')
        count = np.expm1(10*data[:,I,J,1]).sum(1)
        np.testing.assert_allclose(np.log1p(count),old['graph'][:,1],atol=2e-6)
    np.savez(path,ids=ids,relations=data)
    print(folder.name,len(ids),'queries matched pilot histories',flush=True)


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    args = parser.parse_args()
    for cohort in COHORTS:
        build(args.screen/cohort)
