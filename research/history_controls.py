"""Post-hoc retraining checks. Freeze the validation-selected model in every fold."""
import argparse
import os
from pathlib import Path

import numpy as np
import torch

from architectures import align_pairs, targets
from build import outside_repo
from history_models import PERIODS, estimate, read_history, tensors
from memory import FIELDS
from pairs import COHORTS
from pilot import SEEDS, load, partition
from screen import PRIVATE
from training import device_for

CONTROLS = ('empty','short','at_event','shuffle')


def intervene(history,group,mode):
    x,g = history.copy(),group.copy()
    if mode=='empty':
        x.fill(0)
    elif mode=='short':
        x[:,:,:-6] = 0
        g[:,:,:-6] = 0
    elif mode=='at_event':
        # Drop older-article snapshot attributes while retaining delay, rank,
        # age, prior gap and prior account activity.
        omit = ('size','growth','relative_position','first_time_fraction','mean_log_activity','recent_growth')
        x[...,[FIELDS.index(k) for k in omit]] = 0
    elif mode=='shuffle':
        priority = np.random.default_rng(17).random(g.shape)
        priority[g==0] = -1
        index = priority.argsort(axis=2)
        g = np.take_along_axis(g,index,axis=2)
        x = np.take_along_axis(x,index[...,None],axis=2)
    else:
        raise ValueError(mode)
    return x,g


def control(folder,target,runs,device):
    expansion = target=='expansion'
    arrays,meta = load(folder,target)
    ids = meta['article_id']
    pairs = align_pairs(folder,ids)
    x,group = read_history(folder,ids)
    labels = targets(folder,ids) if expansion else meta[target].astype('f')
    y = torch.as_tensor(labels,device=device)
    for i,fold in enumerate(PERIODS):
        stem = f'{folder.name}-{target}-{i}'
        path = runs/(stem+'-checks.npz')
        if path.exists():
            raise FileExistsError(path)
        split = partition(meta['cutoff'],fold)
        train,_,test = split
        with np.load(runs/(stem+'.npz')) as run:
            winner = str(run['winner'])
            np.testing.assert_array_equal(run['ids'],ids[test])
        forecasts = {}
        for name in CONTROLS:
            events,links = intervene(x,group,name)
            features = tensors(arrays,pairs,events,links,train,device)
            forecasts[name] = np.stack([estimate(winner,features,y,split,seed,expansion)
                                        for seed in SEEDS])
        np.savez(path,**forecasts,ids=ids[test].astype(str),winner=winner,
                 device=str(device),seeds=SEEDS)
        print(stem,winner,flush=True)


if __name__=='__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    parser.add_argument('--runs',type=Path,default=PRIVATE/'history-v1')
    args = parser.parse_args()
    torch.set_num_threads(2)
    device = device_for('cuda')
    for cohort in COHORTS:
        for task in ('expansion','label'):
            control(outside_repo(args.screen)/cohort,task,outside_repo(args.runs),device)
