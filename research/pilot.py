"""Rolling fifth-share prediction. All row-level outputs stay private."""
import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import torch
from scipy.sparse import hstack
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits
from torch import nn

from build import outside_repo
from neighborhoods import DAY
from screen import PRIVATE

FOLDS = [('2017-11','2018-01','2018-04'), ('2018-02','2018-04','2018-07')]
SEEDS = [41, 42, 43]


def epoch(month):
    return int(datetime.fromisoformat(month+'-01').replace(tzinfo=timezone.utc).timestamp())


def partition(cutoff, fold):
    val, test, stop = map(epoch, fold)
    # Same one-day embargo on both tasks. Test predictions may mature after stop.
    return (np.flatnonzero((cutoff >= epoch('2017-04')) & (cutoff+DAY < val)),
            np.flatnonzero((cutoff >= val) & (cutoff+DAY < test)),
            np.flatnonzero((cutoff >= test) & (cutoff < stop)))


class Aggregate(nn.Module):
    """Learn scalar attention for neighbor messages. Empty sets return zero."""
    def __init__(self, width):
        super().__init__()
        self.message = nn.Sequential(nn.Linear(width, 8), nn.SiLU())
        self.score = nn.Linear(8, 1)

    def forward(self, x, valid):
        m = self.message(x)
        score = self.score(m).masked_fill(~valid, -1e6)
        return (score.softmax(-2) * m * valid).sum(-2)


class Network(nn.Module):
    def __init__(self, mode, width):
        super().__init__()
        self.mode = mode
        self.peers = Aggregate(2)
        self.articles = Aggregate(10)
        self.accounts = Aggregate(10)
        self.head = nn.Sequential(nn.Linear(width+8, 32), nn.SiLU(), nn.Linear(32, 1))

    def forward(self, base, personal, edge, peer):
        if self.mode == 'tabular':
            return self.head(torch.cat([base, base.new_zeros(len(base), 8)], -1)).squeeze(-1)
        msg = self.peers(peer[...,1:], peer[...,:1].bool()) if self.mode != 'one_hop' else (
            edge.new_zeros(*edge.shape[:-1], 8))
        history = self.articles(torch.cat([edge[...,1:],msg], -1), edge[...,:1].bool())
        early = self.accounts(torch.cat([personal,history], -1), torch.ones_like(personal[...,:1], dtype=torch.bool))
        return self.head(torch.cat([base,early], -1)).squeeze(-1)


def neural(mode, x, y, split, seed):
    train, val, test = split
    torch.manual_seed(seed)
    net = Network(mode, x[0].shape[1])
    opt = torch.optim.AdamW(net.parameters(), lr=.006)
    loss = nn.BCEWithLogitsLoss()
    best = np.inf
    for _ in range(12):
        for batch in torch.as_tensor(train)[torch.randperm(len(train))].split(512):
            opt.zero_grad()
            z = net(*(a[batch] for a in x))
            loss(z, y[batch]).backward()
            opt.step()
        with torch.no_grad():
            score = loss(net(*(a[val] for a in x)), y[val]).item()
            if score < best:
                best = score
                state = {k:v.clone() for k,v in net.state_dict().items()}
    net.load_state_dict(state)
    with torch.no_grad():
        return torch.cat([net(*(a[ix] for a in x)).sigmoid()
                          for ix in torch.as_tensor(test).split(512)]).numpy()


def inputs(mode, arrays, graph, train):
    # Transform only with fixed constants or training data. Static / ordered
    # ignore message ages, keeping the same fourth-order tensor shape.
    index = int(mode != 'static')
    edge, peer = [arrays[k][:,index].copy() for k in ('edge','peer')]
    for x in (edge, peer):
        x[...,1] /= 5
        x[...,2] *= .1 if mode in ('temporal','one_hop') else 0.
    base = StandardScaler().fit(graph[train]).transform(graph).clip(-8,8)
    return [torch.as_tensor(a, dtype=torch.float32) for a in
            (base, arrays['personal']/[5,10], edge, peer)]


def baselines(arrays, host, text, y, split):
    train, _, test = split
    pred = {'prior':np.full(len(test), y[train].mean())}
    prefix = arrays['prefix']
    hist = arrays['personal']
    personal = np.column_stack([prefix, hist.reshape(len(hist),-1), hist.mean(1), hist.max(1),
                                (hist[:,:,0]>0).sum(1)])
    graph = np.column_stack([personal, arrays['graph']])
    for name, features in [('timing',prefix), ('personal',personal), ('graph',graph)]:
        clf = HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=15, l2_regularization=1.,
                                              early_stopping=False, random_state=41)
        clf.fit(features[train], y[train])
        pred[name] = clf.predict_proba(features[test])[:,1]
    vec = TfidfVectorizer(min_df=3, ngram_range=(1,2), sublinear_tf=True).fit(text[train])
    enc = OneHotEncoder(handle_unknown='ignore').fit(host[train,None])
    metadata = hstack([vec.transform(text), enc.transform(host[:,None])], format='csr')
    clf = LogisticRegression(alpha=.5,max_iter=500).fit(metadata[train], y[train])
    pred['headline_host'] = clf.predict_proba(metadata[test])[:,1]
    return pred, graph


def load(folder, target):
    with duckdb.connect() as db:
        for key in ('articles', 'outcomes'):
            db.read_parquet(str(folder/f'{key}.parquet')).create_view(key)
        meta = db.execute("""SELECT article_id,cutoff,host,headline,source,eligible,
            (verdict='fake')::INT AS label,outside_present AS expansion
            FROM outcomes JOIN articles USING(article_id)
            WHERE hours=24 AND boundary_tie=0 ORDER BY cutoff,article_id""").fetchnumpy()
    keep = meta['source']=='gossipcop'
    if target == 'expansion':
        keep &= meta['eligible']==1
    with np.load(folder/'features.npz',allow_pickle=False) as f:
        if not np.array_equal(meta['article_id'], f['ids']):
            raise ValueError('Mismatched features')
        arrays = {key:f[key][keep] for key in f if key!='ids'}
    return arrays, {key:v[keep] for key,v in meta.items()}


def run(folder, target, out):
    folder = outside_repo(folder)
    out = outside_repo(out)
    out.mkdir(parents=True, exist_ok=True)
    arrays, meta = load(folder,target)
    y = meta[target].astype('f')
    for i, fold in enumerate(FOLDS):
        file = out/f'{folder.name}-{target}-{i}.npz'
        if file.exists():
            raise FileExistsError(file)
        split = partition(meta['cutoff'],fold)
        train, val, test = split
        pred, graph = baselines(arrays, meta['host'], meta['headline'], y, split)
        print(file.stem, list(map(len,split)), flush=True)
        for mode in ('tabular','one_hop','static','ordered','temporal'):
            x = inputs(mode, arrays, graph, train)
            pred[mode] = np.stack([neural(mode, x, torch.from_numpy(y), split, seed) for seed in SEEDS])
            print(mode, flush=True)
        np.savez(file, truth=y[test], cutoff=meta['cutoff'][test],
                 unseen=~np.isin(meta['host'][test], meta['host'][train]), **pred)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen', type=Path, default=PRIVATE/'screen-v1')
    p.add_argument('--out', type=Path, default=PRIVATE/'pilot-v2')
    p.add_argument('--cohort', choices=['unique','lexical','removed'], required=True)
    p.add_argument('--target', choices=['label','expansion'], required=True)
    args = p.parse_args()
    with threadpool_limits(limits=2):
        torch.set_num_threads(2)
        run(args.screen/args.cohort, args.target, args.out)
