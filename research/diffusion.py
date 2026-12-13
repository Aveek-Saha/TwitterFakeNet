"""Cache monthly graph filters and retrospective follow features outside Git."""
import argparse
import os
from pathlib import Path

import duckdb
import numpy as np
from scipy import sparse

from build import outside_repo
from follow_graph import communities, read_graph
from pairs import COHORTS
from screen import PRIVATE

DAY = 86400
LOCAL = 9
BLOCKS = dict(local=LOCAL,walk=2*LOCAL,community=LOCAL+4,coverage=3,degree=3,
              follow=2*LOCAL+2,random=2*LOCAL+2)


def normalize(a):
    degree = np.asarray(a.sum(axis=1)).ravel()
    return sparse.diags(1./degree.clip(min=1)) @ a


def roll_history(ts,user,story,n,cut):
    """Only prefix events enter either the diffusion or community operator."""
    stop = np.searchsorted(ts,cut)
    u,s,t = user[:stop],story[:stop],ts[:stop]
    a = sparse.csr_matrix((np.ones(stop,dtype='f'),(u,s)),shape=(n,int(s.max(initial=-1))+1))
    count = np.bincount(u,minlength=n)
    def avg(values):
        return np.bincount(u,weights=values,minlength=n)/count.clip(min=1)
    start = np.full(a.shape[1],cut)
    last = np.zeros(n,dtype=np.int64)
    np.minimum.at(start,s,t)
    np.maximum.at(last,u,t)
    size = np.bincount(s)
    # Strict rank in each historical article. Equal timestamps do not precede one another.
    keys = s.astype('int64')*(1<<32)+t
    ordered = np.sort(keys)
    rank = np.searchsorted(ordered,keys)-np.searchsorted(ordered,s.astype('int64')*(1<<32))
    local = np.column_stack([count>0,np.log1p(count),np.where(count>0,np.log1p(cut-last),0),
            avg(t>=cut-7*DAY),avg(t>=cut-60*DAY),avg(rank<5),avg(np.log1p(t-start[s])),
            avg(np.log1p(size[s])),avg(np.log1p(size[s]-rank-1))]).astype('f')
    return local,a


def partition_recent(ts,user,story,cut,n,node_ids=None):
    # Dense IDs only for nodes active in the preceding 60 days.
    sl = slice(*np.searchsorted(ts,[cut-60*DAY,cut]))
    people,u = np.unique(user[sl],return_inverse=True)
    if node_ids is not None:
        # Give Leiden a deterministic order independent of the 2022 list owners.
        order = np.argsort(node_ids[people])
        people,u = people[order],np.argsort(order)[u]
    stories,s = np.unique(story[sl],return_inverse=True)
    labels = np.full(n,-1,dtype='i')
    if len(people):
        size = len(people)+len(stories)
        a = sparse.csr_matrix((np.ones(len(u),dtype='f'),(u,s+len(people))),shape=(size,size))
        labels[people] = communities(a,seed=int(cut))[:len(people)]
    return labels


def group_stats(local,labels,query):
    active = np.flatnonzero(labels>=0)
    ids = labels[active]
    lookup = sparse.csr_matrix((np.ones(len(ids),dtype='f'),(ids,active)),
                              shape=(int(ids.max(initial=-1))+1,len(local)))
    group = labels[query]
    counts = np.bincount(ids)
    means = np.vstack([normalize(lookup)@local,np.zeros((1,local.shape[1]))])
    same = (group[:,:,None]==group[:,None,:]) & (group[:,:,None]>=0)
    diversity = np.asarray([len(set(row)-{-1}) for row in group])
    return np.concatenate([means[group],(group>=0)[...,None],np.log1p(np.append(counts,0)[group])[...,None],
                           same.sum(-1)[...,None],np.broadcast_to(diversity[:,None,None],(*group.shape,1))],2)


def follow_filters(a,query):
    """Normalize along both directions. Rows missing a collected list are empty."""
    n,m = a.shape
    unique,back = np.unique(query,return_inverse=True)
    out = sparse.vstack([a,sparse.csr_matrix((m-n,m),dtype='f')],format='csr')
    # Keep only the early accounts as receivers to avoid a full dense node embedding.
    sub = out[unique]
    ij = np.broadcast_to(back.reshape(query.shape)[:,:,None],(*query.shape,5))
    jj = np.broadcast_to(query[:,None,:],ij.shape)
    links = np.asarray(sub[ij.ravel(),jj.ravel()]).reshape(ij.shape)
    return normalize(sub),normalize(out.T.tocsr()[unique])[:,:n],back.reshape(query.shape),links


def propagate(filters,local,n):
    send,receive,idx,links = filters
    return np.concatenate([(send@local)[idx],(receive@local[:n])[idx],
                           links.sum(2)[...,None],links.sum(1)[...,None]],axis=-1)


def follow_metadata(a,listed,query):
    n = len(listed)
    indegree = np.bincount(a.indices,minlength=a.shape[1])[query]
    total = np.pad(listed,(0,a.shape[1]-n))[query]
    sample = np.pad(np.diff(a.indptr),(0,a.shape[1]-n))[query]
    return (np.stack([query<n,total>0,indegree>0],-1),
            np.log1p(np.stack([total,sample,indegree],-1)))


def rewire(links,seed=123):
    # Keep multiedges and self-loops in this directed configuration model.
    shuffled = sparse.csr_matrix((links.data.copy(),np.random.default_rng(seed).permutation(links.indices),
                                  links.indptr.copy()),shape=links.shape)
    shuffled.sort_indices()
    return shuffled


def build(screen,folder,out):
    dest = out/(screen.name+'.npz')
    if dest.exists():
        raise FileExistsError(dest)
    nodes,links,_,listed = read_graph(folder)
    n = len(listed)
    shuffled = rewire(links)
    with duckdb.connect() as db:
        for name in ('shares','outcomes'):
            db.read_parquet(str(screen/(name+'.parquet'))).create_view(name)
        db.execute("""CREATE TEMP TABLE ranked AS SELECT *,
             row_number() OVER (PARTITION BY article_id ORDER BY ts,user_id) pos,
             dense_rank() OVER (ORDER BY article_id)-1 AS s FROM shares""")
        e = db.execute('SELECT ts,user_id,s FROM ranked ORDER BY ts,user_id,s').fetchnumpy()
        q = db.execute("""SELECT article_id,
             epoch(date_trunc('month',epoch_ms(start_ts*1000)))::BIGINT AS cut,list(user_id ORDER BY pos)
             FROM ranked JOIN outcomes USING(article_id) WHERE hours=24 AND boundary_tie=0 AND pos<=5
             GROUP BY article_id,cut,cutoff ORDER BY cutoff,article_id""").fetchall()
    ids,cuts,accounts = map(np.asarray,zip(*q))
    order = nodes.argsort()
    def index(value):
        idx = order[nodes[order].searchsorted(value)]
        np.testing.assert_array_equal(nodes[idx],value)
        return idx
    user,query = index(e['user_id']),index(accounts)
    ts,s = e['ts'],e['s']
    data = {k:np.zeros((*query.shape,w),dtype='f') for k,w in BLOCKS.items()}
    coverage,degree = follow_metadata(links,listed,query)
    data['coverage'][:] = coverage
    data['degree'][:] = degree
    # Pre-2017 origins have no monthly context, including long-running stories
    # whose fifth share enters a later period. The base history remains available.
    for cut in np.unique(cuts[(cuts>=1483228800)&(cuts<1533081600)]):
        rows = np.flatnonzero(cuts==cut)
        early = query[rows]
        local,a = roll_history(ts,user,s,len(nodes),cut)
        data['local'][rows] = local[early]
        forward,back = normalize(a),normalize(a.T.tocsr())
        one = forward@(back@local)
        data['walk'][rows] = np.concatenate([one[early],(forward[np.unique(early)]@(back@one))[
            np.searchsorted(np.unique(early),early)]],axis=2)
        labels = partition_recent(ts,user,s,cut,len(nodes),nodes)
        data['community'][rows] = group_stats(local,labels,early)
        for name,source in [('follow',links),('random',shuffled)]:
            data[name][rows] = propagate(follow_filters(source,early),local,n)
        print(screen.name,cut,len(rows),int(labels.max())+1,flush=True)
    if not all(np.isfinite(v).all() for v in data.values()):
        raise ValueError('Invalid graph covariate')
    np.savez(dest,ids=ids,cuts=cuts,**data)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    p.add_argument('--folder',type=Path,default=PRIVATE/'following-v1')
    p.add_argument('--out',type=Path,default=PRIVATE/'diffusion-v2')
    p.add_argument('--cohorts',nargs='+',choices=COHORTS,default=COHORTS)
    args = p.parse_args()
    out = outside_repo(args.out)
    out.mkdir(parents=True,exist_ok=True)
    for cohort in args.cohorts:
        build(outside_repo(args.screen)/cohort,outside_repo(args.folder),out)
