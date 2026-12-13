"""Experimental temporal co-sharing graph and multi-state audience forecasts."""
import argparse
import os
import time
from pathlib import Path

import duckdb
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from build import outside_repo
from pairs import CHANNELS, COHORTS
from pilot import Aggregate, FOLDS, SEEDS, Network, inputs, load, partition, summaries
from screen import PRIVATE
from training import device_for, fit

DIRECT = ('temporal', 'pooled', 'untimed', 'permuted', 'pairs')
HEADS = ('independent','transition')
CHECKS = ('pooled_transition','permuted_transition','blank_transition')
CONTROLS = tuple(f'{m}_{h}' for m in ('tabular','temporal') for h in HEADS)


class PairNetwork(Network):
    """Edge-conditioned attention on the five users following causal history encoding."""
    def __init__(self, mode, width):
        super().__init__('temporal',width)
        self.variant = mode.removesuffix('_transition')
        self.messages = Aggregate(20+len(CHANNELS))
        self.register_buffer('off_diagonal',~torch.eye(5,dtype=torch.bool)[None,:,:,None])
        if mode in CHECKS:
            mode = 'transition'
        outputs = {'independent':9, 'transition':11}.get(mode,1)
        self.head = nn.Sequential(nn.Linear(width+16,32),nn.SiLU(),nn.Linear(32,outputs))

    def forward(self, base, personal, edge, peer, pairs):
        nodes = torch.cat([personal,self.encode(edge,peer)],dim=-1)
        own = self.accounts(nodes,torch.ones_like(nodes[...,:1],dtype=torch.bool))
        if self.variant == 'pooled':
            # Keep the full edge multiset but erase which endpoints it belongs to.
            nodes = nodes.mean(1,keepdim=True).expand_as(nodes)
        dst = nodes.unsqueeze(2).expand(-1,-1,5,-1)
        source = dst.transpose(1,2)
        messages = torch.cat([dst,source,pairs],dim=-1)
        if self.variant == 'pooled':
            context = self.messages(messages.flatten(1,2),self.off_diagonal.flatten(1,2))
        else:
            context = self.messages(messages,self.off_diagonal).mean(1)
        return self.head(torch.cat([base,own,context],dim=-1)).squeeze(-1)


def transitions(logits):
    """State 0 = no return, 1 = linked only, 2 = outside (absorbing)."""
    # From 0 each interval has a free distribution. Only intervals 2 and 3
    # need a parameter for moving from 1 to 2. State 1 is impossible at t=0.
    start = logits[:,:9].reshape(-1,3,3).softmax(-1)
    move = F.pad(logits[:,9:].sigmoid(),(1,0))
    zero = torch.zeros_like(move)
    linked = torch.stack([zero,1-move,move],-1)
    outside = torch.stack([zero,zero,1+zero],-1)
    return torch.stack([start,linked,outside],dim=-2)


def rollout(logits):
    matrices = transitions(logits)
    p = matrices[:,0,0]
    result = [p]
    for matrix in matrices[:,1:].unbind(1):
        p = (p.unsqueeze(-1)*matrix).sum(-2)
        result.append(p)
    return torch.stack(result,1)


def path_loss(logits, states):
    previous = F.pad(states[:,:-1],(1,0))
    matrix = transitions(logits)
    probs = matrix.flatten(2).gather(2,(3*previous+states).unsqueeze(-1))
    return -probs.clamp_min(1e-30).log().mean()


def targets(folder, ids):
    with duckdb.connect() as db:
        db.read_parquet(str(folder/'outcomes.parquet')).create_view('outcomes')
        states = dict(db.execute("""SELECT article_id,
                    list(linked_only + 2*outside_present ORDER BY hours)
                    FROM outcomes WHERE eligible=1 AND hours IN (1,6,24)
                    GROUP BY article_id""").fetchall())
    y = np.array([states[s] for s in ids],dtype=np.int64)
    if y.shape!=(len(ids),3) or (np.diff(y,axis=1)<0).any() or y.max()>2:
        raise ValueError('Invalid audience trajectory')
    return y


def align_pairs(folder,ids):
    with np.load(folder/'pairs.npz',allow_pickle=False) as data:
        pos = {s:i for i,s in enumerate(data['ids'])}
        return data['relations'][[pos[s] for s in ids]]


def transform(pairs,mode):
    if mode=='blank_transition':
        return np.zeros_like(pairs)
    if mode=='untimed':
        pairs = pairs.copy()
        pairs[...,4:] = 0
    elif mode in ('permuted','permuted_transition'):
        # Randomly reassign node identities for the pair graph alone. Preserve
        # symmetry, signed lead, and the graph's internal topology.
        permutation = np.random.default_rng(104).random(pairs.shape[:2]).argsort(1)
        pairs = pairs[np.arange(len(pairs))[:,None,None],permutation[:,:,None],permutation[:,None,:]]
    return pairs


def estimate(mode,x,y,states,split,seed):
    torch.manual_seed(seed)
    if mode=='temporal':
        return fit(Network(mode,x[0].size(1)),x[:4],y,split,seed)
    if mode in CONTROLS:
        encoder,mode = mode.split('_')
        model = Network(encoder,x[0].size(1))
        model.head[-1] = nn.Linear(32,9 if mode=='independent' else 11)
        x = x[:4]
    else:
        model = PairNetwork(mode,x[0].size(1))
        if mode in CHECKS:
            mode = 'transition'
    if mode not in HEADS:
        return fit(model,x,y,split,seed)
    if mode=='independent':
        objective = lambda z,s:F.cross_entropy(z.reshape(-1,3),s.flatten())
        predict = lambda z:z.reshape(-1,3,3).softmax(-1)[...,2]
    else:
        objective = path_loss
        predict = lambda z:rollout(z)[...,2]
    return fit(model,x,states,split,seed,objective,predict,lambda s:(s[:,-1]==2).float())


def experiment(folder,target,out,device,group):
    arrays,meta = load(folder,target)
    ids = meta['article_id']
    pairs = align_pairs(folder,ids)
    graph = summaries(arrays)[-1]
    y = torch.as_tensor(meta[target],device=device,dtype=torch.float32)
    states = None
    if target=='expansion':
        states = torch.as_tensor(targets(folder,ids),device=device)
        if not torch.equal(states[:,-1]==2,y.bool()):
            raise ValueError('24h outcome mismatch')
    for i,fold in enumerate(FOLDS):
        suffix = '-'+group if group else ''
        path = out/f'{folder.name}-{target}-{i}{suffix}.npz'
        if path.exists():
            raise FileExistsError(path)
        split = partition(meta['cutoff'],fold)
        train,_,test = split
        pred = dict(truth=meta[target][test],cutoff=meta['cutoff'][test],
                    device=str(device),seeds=SEEDS,torch_version=str(torch.__version__))
        if states is not None:
            pred['states'] = states[test].cpu().numpy()
        shared = [a.to(device) for a in inputs('temporal',arrays,graph,train)]
        modes = DIRECT + (HEADS if states is not None else ())
        if group:
            modes = CONTROLS if group=='controls' else CHECKS
        for mode in modes:
            started = time.monotonic()
            x = shared + [torch.as_tensor(transform(pairs,mode),device=device)]
            result = np.stack([estimate(mode,x,y,states,split,seed) for seed in SEEDS])
            if not np.isfinite(result).all():
                raise ValueError('Nonfinite predictions')
            pred[mode] = result
            print(path.stem,mode,round(time.monotonic()-started,2),'s',flush=True)
        np.savez(path,**pred)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    p.add_argument('--out',type=Path,default=PRIVATE/'architectures-v1')
    p.add_argument('--device',choices=('cuda','cpu'),default='cuda')
    p.add_argument('--cohorts',nargs='+',choices=COHORTS,default=COHORTS)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--controls',dest='group',action='store_const',const='controls',
                       help='Fit multi-horizon heads without pair messages')
    group.add_argument('--checks',dest='group',action='store_const',const='checks',
                       help='Test the transition model with altered pair information')
    args = p.parse_args()
    torch.set_num_threads(2)
    device = device_for(args.device)
    out = outside_repo(args.out)
    out.mkdir(parents=True,exist_ok=True)
    for cohort in args.cohorts:
        for target in (('expansion',) if args.group else ('label','expansion')):
            experiment(outside_repo(args.screen)/cohort,target,out,device,args.group)
    if device.type=='cuda':
        print('Peak CUDA allocation',torch.cuda.max_memory_allocated(),'bytes')
