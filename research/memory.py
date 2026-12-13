"""Frozen account–article incidence and local audience histories, without verdicts."""
import argparse
import os
from pathlib import Path

import duckdb
import numpy as np

from build import outside_repo
from pairs import COHORTS
from screen import PRIVATE

LENGTH = 12
STRIDE = 1 << 32
FIELDS = ('age', 'delay', 'position', 'prior_gap', 'size', 'growth', 'relative_position',
          'first_time_fraction', 'mean_log_activity', 'recent_growth', 'prior_activity')


def history(ts, user, story, origin, accounts, length=LENGTH):
    """Use dense nonnegative identifiers. The matching query story starts at origin."""
    if ts.min() <= 0 or ts.max() >= STRIDE or min(user.min(), story.min()) < 0:
        raise ValueError('Invalid timestamps or indices')
    # One event per user–story pair. Stable deterministic order for concurrent shares.
    user_order = np.lexsort((story, ts, user))
    article_order = np.lexsort((user, ts, story))
    ukey = (user * STRIDE + ts)[user_order]
    akey = (story * STRIDE + ts)[article_order]
    ustart = np.searchsorted(ukey, np.arange(max(user.max(),accounts.max())+1) * STRIDE)
    astart = np.searchsorted(akey, np.arange(story.max()+1) * STRIDE)
    degree = np.searchsorted(ukey, user*STRIDE + ts) - ustart[user]
    ends = np.searchsorted(ukey, accounts*STRIDE + origin[:,None])
    # Right-align so the most recent real event is always last.
    index = ends[:,:,None] + np.arange(-length,0)
    valid = index >= ustart[accounts,None]
    event = user_order[index.clip(min=0)]
    selected = event[valid]
    s, t = story[selected], ts[selected]
    freeze = np.broadcast_to(origin[:,None,None],valid.shape)[valid]
    if (t>=freeze).any():
        raise ValueError('Sampled a future share')
    first = astart[s]
    end = np.searchsorted(akey, s*STRIDE + freeze)
    start = np.searchsorted(akey, s*STRIDE + t)
    after = np.searchsorted(akey, s*STRIDE + t, side='right')
    # Activity on the earlier story during the first day after the sampled share,
    # truncated strictly before the current query. Exclude concurrent arrivals.
    day = np.minimum(end,np.searchsorted(akey,s*STRIDE+t+86400,side='right'))
    def article_mean(v):
        prefix = np.concatenate(([0.],np.cumsum(v[article_order],dtype=np.float64)))
        return (prefix[end]-prefix[first])/(end-first)
    gap = np.where(start==first,0,t-ts[article_order[start-1]])
    x = np.zeros((*valid.shape,len(FIELDS)),dtype='f')
    x[valid] = np.column_stack((
        np.log1p(freeze-t), np.log1p(t-ts[article_order[first]]), np.log1p(start-first),
        np.log1p(gap), np.log1p(end-first), np.log1p(end-after), (start-first)/(end-first),
        article_mean(degree==0), article_mean(np.log1p(degree)), np.log1p(day-after),
        np.log1p(degree[selected])))
    # Local incidence labels are only used to group equal articles within a query.
    ids = np.where(valid,story[event]+1,0).reshape(len(origin),-1)
    order = ids.argsort(1)
    sorted_ids = np.take_along_axis(ids,order,axis=1)
    groups = (np.diff(sorted_ids,axis=1,prepend=0)!=0).cumsum(1)
    local = np.take_along_axis(groups,order.argsort(1),axis=1).reshape(valid.shape)
    return x, local.astype('int16'), ends-ustart[accounts]


def build(folder):
    folder = outside_repo(folder)
    path = folder/'memory.npz'
    if path.exists():
        raise FileExistsError(path)
    with duckdb.connect(config={'threads':4}) as db:
        for key in ('shares','outcomes'):
            db.read_parquet(str(folder/f'{key}.parquet')).create_view(key)
        db.execute("""CREATE TEMP TABLE ranked AS
            SELECT ts,article_id,dense_rank() OVER (ORDER BY user_id)-1 AS u,
                   dense_rank() OVER (ORDER BY article_id)-1 AS s,
                   row_number() OVER (PARTITION BY article_id ORDER BY ts,user_id) AS pos
            FROM shares""")
        events = db.execute('SELECT ts,u,s FROM ranked').fetchnumpy()
        queries = db.execute("""SELECT article_id,start_ts,list(u ORDER BY pos)
            FROM ranked JOIN outcomes USING(article_id)
            WHERE hours=24 AND boundary_tie=0 AND pos<=5
            GROUP BY article_id,start_ts,cutoff ORDER BY cutoff,article_id""").fetchall()
    ids,origin,accounts = map(np.asarray,zip(*queries))
    x,incidence,degree = history(events['ts'],events['u'],events['s'],origin,accounts)
    with np.load(folder/'features.npz') as ref:
        np.testing.assert_array_equal(ids,ref['ids'])
        np.testing.assert_allclose(np.log1p(degree),ref['personal'][:,:,0],atol=1e-6)
        np.testing.assert_allclose(x[:,:,-1,0],ref['personal'][:,:,1],atol=1e-6)
        np.testing.assert_allclose(x[:,:,-6:,2][:,:,::-1],ref['edge'][:,1,:,:,1],atol=1e-6)
    np.savez(path,ids=ids,x=x,incidence=incidence)
    print(folder.name,len(ids),'verified histories',flush=True)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    args = p.parse_args()
    for cohort in COHORTS:
        build(args.screen/cohort)
