"""Construct the observed directed follower graph and its aggregate community view."""
import argparse
import json
import os
import random
from pathlib import Path

import duckdb
import igraph as ig
import numpy as np
from scipy import sparse

from build import ROOT, outside_repo
from screen import PRIVATE


def communities(graph, seed=193):
    """Use the undirected projection for membership, preserving reciprocity as weight."""
    ig.set_random_number_generator(random.Random(seed))
    row,col = graph.nonzero()
    g = ig.Graph(n=graph.shape[0], edges=np.column_stack([row,col]), directed=False)
    membership = g.community_leiden(objective_function='modularity',n_iterations=2).membership
    group = np.asarray(membership)
    order = np.argsort(-np.bincount(group),kind='stable')
    return np.argsort(order)[group]


def internal_graph(owners,offsets,targets,sharers):
    # The first rows always correspond to list owners, even with empty lists.
    nodes = np.concatenate([owners,np.setdiff1d(sharers,owners)])
    order = np.argsort(nodes)
    ids = nodes[order]
    rows,cols = [],[]
    for start in range(0,len(targets),1_000_000):
        block = targets[start:start+1_000_000]
        pos = ids.searchsorted(block).clip(max=len(ids)-1)
        keep = np.flatnonzero(ids[pos]==block)
        rows.append((offsets.searchsorted(start+keep,side='right')-1).astype('i'))
        cols.append(order[pos[keep]].astype('i'))
    src,dst = map(np.concatenate,(rows,cols))
    return nodes,sparse.csr_matrix((np.ones(len(src),dtype='f'),(src,dst)),shape=(len(owners),len(nodes)))


def public_graph(graph,group):
    sizes = np.bincount(group)
    # Merge small groups into a residual bucket. No individual account appears.
    k = min(40,int((sizes>=25).sum()))
    merged = np.minimum(group,k)
    row,col = graph.nonzero()
    count = np.bincount(merged)
    m = len(count)
    key = merged[row]*m+merged[col]
    totals = np.bincount(key,minlength=m*m).reshape(m,m)
    nodes = [[int(n),int(totals[i,i])] for i,n in enumerate(count)]
    links = []
    for i,j in zip(*np.where(totals>=10)):
        if i==j:
            continue
        mask = key==i*m+j
        if min(len(np.unique(row[mask])),len(np.unique(col[mask])))>=5:
            links.append([int(i),int(j),int(totals[i,j])])
    return dict(nodes=nodes,links=links,residual=k if k<m else -1)


def build(folder,graph,publish):
    folder = outside_repo(folder)
    with np.load(folder/'lists.npz') as f:
        owners,offsets,targets = (f[k] for k in ('owners','offsets','targets'))
    with duckdb.connect() as db:
        db.read_parquet(str(outside_repo(graph)/'shares.parquet')).create_view('shares')
        sharers = db.execute('SELECT DISTINCT user_id FROM shares').fetchnumpy()['user_id']
    nodes,links = internal_graph(owners,offsets,targets,sharers)
    n = len(owners)
    core = links[:,:n].tocsr()
    print('Owners, retained edges, owner edges',n,links.nnz,core.nnz,flush=True)
    membership = communities(core)
    np.savez(folder/'graph.npz',nodes=nodes,indptr=links.indptr,indices=links.indices,
             group=membership,listed=np.diff(offsets))
    data = public_graph(core,membership)
    data.update(owners=n,empty=int((np.diff(offsets)==0).sum()),edges=core.nnz,
                reciprocal=core.multiply(core.T).nnz,
                retained=links.nnz,total=len(targets),sharers=len(sharers),
                ownersSharing=int(np.isin(owners,sharers).sum()),
                reached=int(np.isin(nodes[np.unique(links.indices)],sharers).sum()))
    print({k:v for k,v in data.items() if k not in ('nodes','links')})
    print('Community sizes',np.bincount(membership)[:40],len(data['links']),flush=True)
    if publish:
        (ROOT/'web/followSummary.js').write_text('// Aggregate counts only. See research/follow_graph.py\nexport default '+
                                                 json.dumps(data)+';\n')


def read_graph(folder):
    with np.load(outside_repo(folder)/'graph.npz') as f:
        nodes,ptr,ids,group,listed = (f[k] for k in ('nodes','indptr','indices','group','listed'))
    a = sparse.csr_matrix((np.ones(len(ids),dtype='f'),ids,ptr),shape=(len(group),len(nodes)))
    return nodes,a,group,listed


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=PRIVATE/'following-v1')
    p.add_argument('--graph',type=Path,default=PRIVATE/'graph-v1')
    p.add_argument('--publish',action='store_true')
    build(**vars(p.parse_args()))
