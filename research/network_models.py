"""Monthly propagation models with separate retrospective follower controls."""
import argparse
import os
from pathlib import Path

import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
from torch import nn

from architectures import align_pairs, path_loss, rollout, targets
from build import outside_repo
from diffusion import BLOCKS
from history_models import PERIODS, HistoryModel, read_history, tensors
from pairs import COHORTS
from pilot import SEEDS, load, partition
from screen import PRIVATE
from training import device_for, fit

HISTORY = ('blind','local','walk','community','both')
RETRO = ('coverage','degree','random','follow')
MODES = HISTORY+RETRO
PARTS = ('local','walk','community','coverage','degree','follow')


def channels(mode):
    result = []
    if mode!='blind':
        result.append('local')
    if mode in ('walk','both',*RETRO):
        result.append('walk')
    if mode in ('community','both',*RETRO):
        result.append('community')
    if mode in RETRO:
        result.append('coverage')
    if mode in ('degree','random','follow'):
        result.append('degree')
    if mode in ('random','follow'):
        result.append(mode)
    return result


def context(blocks,mode):
    keys = channels(mode)
    parts = ('random' if k=='follow' and mode=='random' else k for k in PARTS)
    return torch.cat([blocks[k] if k in keys else torch.zeros_like(blocks[k]) for k in parts],-1)


class DiffusionModel(HistoryModel):
    """Learn a shared nonlinear filter across scales before pooling the five nodes."""
    def __init__(self,width,expansion):
        super().__init__('recurrent' if expansion else 'summary',width+24,expansion)
        self.mix = nn.Sequential(nn.Linear(sum(BLOCKS[k] for k in PARTS),12,bias=False),nn.SiLU())

    def forward(self,base,personal,x,group,propagated):
        h = self.mix(propagated)
        return super().forward(torch.cat([base,h.mean(1),h.amax(1)],-1),personal,x,group)


def standardized(blocks,train,device):
    result = {}
    for k,v in blocks.items():
        scale = StandardScaler().fit(v[train].reshape(-1,v.shape[-1]))
        z = scale.transform(v.reshape(-1,v.shape[-1])).reshape(v.shape).clip(-8,8)
        result[k] = torch.as_tensor(z,dtype=torch.float32,device=device)
    return result


def run(folder,cache,out,device,task):
    expansion = task=='expansion'
    arrays,meta = load(folder,task)
    ids = meta['article_id']
    pairs = align_pairs(folder,ids)
    x,group = read_history(folder,ids)
    with np.load(cache/(folder.name+'.npz')) as f:
        pos = {s:i for i,s in enumerate(f['ids'])}
        rows = [pos[s] for s in ids]
        blocks = {k:f[k][rows] for k in BLOCKS}
        cuts = f['cuts'][rows]
    truth = meta[task]
    labels = targets(folder,ids) if expansion else truth.astype('f')
    y = torch.as_tensor(labels,device=device)
    for i,fold in enumerate(PERIODS):
        dest = out/f'{folder.name}-{task}-{i}.npz'
        if dest.exists():
            raise FileExistsError(dest)
        split = partition(meta['cutoff'],fold)
        train,_,test = split
        _,shared = tensors(arrays,pairs,x,group,train,device)
        blocks_gpu = standardized(blocks,train,device)
        pred = {}
        for mode in MODES:
            data = shared+[context(blocks_gpu,mode)]
            forecasts = []
            for seed in SEEDS:
                torch.manual_seed(seed)
                net = DiffusionModel(shared[0].size(1),expansion)
                if expansion:
                    p = fit(net,data,y,split,seed,path_loss,lambda z:rollout(z)[...,2],
                            lambda s:(s[:,-1]==2).float())
                else:
                    p = fit(net,data,y,split,seed)
                forecasts.append(p)
            pred[mode] = np.stack(forecasts)
            if not np.isfinite(pred[mode]).all():
                raise ValueError('Invalid forecasts')
        np.savez(dest,**pred,truth=truth[test],labels=labels[test],ids=ids[test].astype(str),
                 cutoff=meta['cutoff'][test],cuts=cuts[test],seeds=SEEDS,device=str(device),
                 version=str(torch.__version__),observed=blocks['coverage'][test],
                 direct=blocks['follow'][test,:,-2],membership=blocks['community'][test,:,-4:])
        print(dest.stem,len(test),'done',flush=True)


if __name__=='__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    p.add_argument('--cache',type=Path,default=PRIVATE/'diffusion-v2')
    p.add_argument('--out',type=Path,default=PRIVATE/'network-v1')
    p.add_argument('--cohorts',nargs='+',choices=COHORTS,default=COHORTS)
    args = p.parse_args()
    device = device_for('cuda')
    torch.set_num_threads(2)
    out = outside_repo(args.out)
    out.mkdir(parents=True,exist_ok=True)
    for cohort in args.cohorts:
        for task in ('label','expansion'):
            run(outside_repo(args.screen)/cohort,outside_repo(args.cache),out,device,task)
