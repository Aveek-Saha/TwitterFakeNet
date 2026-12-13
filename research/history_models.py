"""Compare pooled messages, incidence propagation and recurrent account memory."""
import argparse
import os
from pathlib import Path

import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
from torch import nn

from architectures import PairNetwork, align_pairs, path_loss, rollout, targets
from build import outside_repo
from memory import FIELDS
from pairs import COHORTS, I, J
from pilot import FOLDS, SEEDS, Network, inputs, load, partition, summaries
from screen import PRIVATE
from training import device_for, fit

PERIODS = [*FOLDS, ('2018-05','2018-07','2018-08')]
CANDIDATES = ('summary','separate','hypergraph','recurrent','hybrid')
MODES = ('reference',*CANDIDATES)


def article_messages(z, group):
    """Send each account's message to the other members of each article."""
    ids = group.flatten(1)
    same = (ids.unsqueeze(1)==ids.unsqueeze(2)) & (ids.unsqueeze(2)>0)
    weights = same.to(z.dtype)
    # Include self in the average, and supply multiplicity separately.
    count = weights.sum(-1,keepdim=True)
    average = torch.bmm(weights/count.clamp_min(1),z.flatten(1,2))
    return torch.cat([average,count/5],-1).view(*group.shape,-1)


class HistoryModel(nn.Module):
    def __init__(self, mode, width, expansion):
        super().__init__()
        self.mode = mode
        self.embed = nn.Sequential(nn.Linear(len(FIELDS)+2,16), nn.SiLU())
        self.receive = nn.Sequential(nn.Linear(33,16),nn.SiLU())
        self.update = nn.GRU(16,16,batch_first=True,bias=False)
        self.head = nn.Sequential(nn.Linear(width+32,48),nn.SiLU(),nn.Linear(48,11 if expansion else 1))

    def forward(self, base, personal, x, group):
        valid = (group>0).unsqueeze(-1)
        descriptors = personal.unsqueeze(2).expand(-1,-1,x.size(2),-1)
        sent = self.embed(torch.cat([x,descriptors],-1))*valid
        if self.mode in ('hypergraph','hybrid'):
            article = article_messages(sent,group)
        else:
            # Singleton article control with the same parameter count.
            article = torch.cat([sent,valid.to(sent.dtype)/5],-1)
        received = self.receive(torch.cat([sent,article],-1))*valid
        if self.mode in ('hybrid','recurrent'):
            # Bias-free GRU leaves state zero through the left-padding.
            _,last = self.update(received.flatten(0,1))
            members = last.reshape(len(base),5,-1)
        elif self.mode=='summary':
            # A learned set encoder without grouping events by account or article.
            members = received.flatten(1,2)
        else:
            members = received.sum(2)/valid.sum(2).clamp_min(1)
        pooled = torch.cat([members.mean(1),members.amax(1)],-1)
        return self.head(torch.cat([base,pooled],-1)).squeeze(-1)


def read_history(folder, ids):
    with np.load(folder/'memory.npz') as data:
        index = {s:i for i,s in enumerate(data['ids'])}
        rows = [index[s] for s in ids]
        return data['x'][rows],data['incidence'][rows]


def tensors(arrays,pairs,x,group,train,device):
    graph = summaries(arrays)[-1]
    previous = inputs('temporal',arrays,graph,train)+[torch.from_numpy(pairs)]
    # Both directions for lead, so signed order is treated symmetrically.
    pair_stats = pairs[:,I,J].copy()
    pair_stats[:,:,-1] = np.abs(pair_stats[:,:,-1])
    dense = np.column_stack([graph,pair_stats.mean(1),pair_stats.max(1)])
    base = StandardScaler().fit(dense[train]).transform(dense).clip(-8,8)
    scale = StandardScaler().fit(x[train][group[train]>0])
    history = scale.transform(x.reshape(-1,x.shape[-1])).reshape(x.shape).clip(-8,8)
    new = [torch.as_tensor(base,dtype=torch.float32),previous[1],torch.from_numpy(history),torch.from_numpy(group)]
    return tuple([[v.to(device) for v in seq] for seq in (previous,new)])


def estimate(mode,features,y,split,seed,expansion):
    torch.manual_seed(seed)
    old,new = features
    if mode=='reference':
        model = PairNetwork('pooled_transition',old[0].size(1)) if expansion else Network('temporal',old[0].size(1))
        data = old if expansion else old[:4]
    else:
        model = HistoryModel(mode,new[0].size(1),expansion)
        data = new
    if expansion:
        return fit(model,data,y,split,seed,path_loss,lambda z:rollout(z)[...,2],
                   lambda s:(s[:,-1]==2).float())
    return fit(model,data,y,split,seed)


def log_loss(y,p):
    p = np.clip(p.astype(float),1e-7,1-1e-7)
    return float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p)))


def choose(validation, truth):
    # Model selection uses the earlier validation window only.
    losses = [log_loss(truth,validation[k].mean(0)) for k in MODES]
    return MODES[1+int(np.argmin(losses[1:]))],losses


def run(folder,target,out,device):
    expansion = target=='expansion'
    arrays,meta = load(folder,target)
    ids = meta['article_id']
    pairs = align_pairs(folder,ids)
    history,group = read_history(folder,ids)
    truth = meta[target]
    labels = targets(folder,ids) if expansion else truth.astype('f')
    if expansion:
        np.testing.assert_array_equal(labels[:,-1]==2,truth)
    y = torch.as_tensor(labels,device=device)
    for i,fold in enumerate(PERIODS):
        dest = out/f'{folder.name}-{target}-{i}.npz'
        if dest.exists():
            raise FileExistsError(dest)
        train,val,test = partition(meta['cutoff'],fold)
        features = tensors(arrays,pairs,history,group,train,device)
        # fit returns probabilities only, with checkpoint selection on val.
        split = (train,val,np.concatenate([val,test]))
        forecasts,validation = {},{}
        for mode in MODES:
            pred = np.stack([estimate(mode,features,y,split,seed,expansion) for seed in SEEDS])
            if not np.isfinite(pred).all():
                raise ValueError('Nonfinite prediction')
            forecasts[mode] = pred[:,len(val):]
            validation[mode] = pred[:,:len(val),-1] if expansion else pred[:,:len(val)]
        winner,losses = choose(validation,truth[val])
        print(dest.stem,'validation',np.round(losses,5),winner,flush=True)
        np.savez(dest,**forecasts,winner=winner,validation=losses,ids=ids[test].astype(str),
                 cutoff=meta['cutoff'][test],truth=truth[test],labels=labels[test],seeds=SEEDS,
                 device=str(device),version=str(torch.__version__))


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    parser.add_argument('--out',type=Path,default=PRIVATE/'history-v1')
    parser.add_argument('--cohorts',nargs='+',choices=COHORTS,default=COHORTS)
    args = parser.parse_args()
    torch.set_num_threads(2)
    device = device_for('cuda')
    out = outside_repo(args.out)
    out.mkdir(parents=True,exist_ok=True)
    for cohort in args.cohorts:
        for task in ('expansion','label'):
            run(outside_repo(args.screen)/cohort,task,out,device)
    print('Peak CUDA bytes',torch.cuda.max_memory_allocated())
