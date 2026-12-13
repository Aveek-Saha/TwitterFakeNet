"""Report rolling forecasts and keep July separate from the original pilot."""
import argparse
import json
from pathlib import Path

import numpy as np

from build import ROOT, outside_repo
from history_models import MODES, PERIODS
from history_controls import CONTROLS
from pairs import COHORTS
from pilot import SEEDS, epoch, load, partition
from score import control, losses, paired, scores
from screen import PRIVATE


def read_fold(runs,cohort,target,i):
    with np.load(runs/f'{cohort}-{target}-{i}.npz') as data:
        r = dict(data)
    np.testing.assert_array_equal(r['seeds'],SEEDS)
    _,start,end = PERIODS[i]
    ts = r['cutoff']
    if not ((ts>=epoch(start)) & (ts<epoch(end))).all():
        raise ValueError('Invalid period')
    if str(r['device'])!='cuda' or not np.isfinite(r['validation']).all():
        raise ValueError('Expected CUDA run with valid selection scores')
    winner = MODES[1+int(np.argmin(r['validation'][1:]))]
    if winner!=str(r['winner']):
        raise ValueError('Model selected with wrong criterion')
    r['selected'] = r[winner]
    with np.load(runs/f'{cohort}-{target}-{i}-checks.npz') as checks:
        for k in ('winner','ids','seeds','device'):
            np.testing.assert_array_equal(r[k],checks[k])
        r.update({k:checks[k] for k in CONTROLS})
    return r


def report(runs,cohort,target,indices):
    folds = [read_fold(runs,cohort,target,i) for i in indices]
    ids,ts,y = [np.concatenate([f[key] for f in folds]) for key in ('ids','cutoff','truth')]
    if len(set(ids))!=len(ids) or (np.diff(ts)<0).any():
        raise ValueError('Duplicated or misordered test stories')
    results = dict(n=len(y),positive=int(y.sum()),metrics={},comparisons={},
                   choices=[str(f['winner']) for f in folds])
    print(cohort,target,indices,len(y),int(y.sum()),results['choices'])
    loss = {}
    for mode in (*MODES,'selected',*CONTROLS):
        p = np.concatenate([f[mode] for f in folds],axis=1)
        if not np.isfinite(p).all() or p.min()<0 or p.max()>1:
            raise ValueError('Invalid probability')
        if target=='expansion':
            if np.any(np.diff(p,axis=2)<-1e-6):
                raise ValueError('Outside probability declined')
            if mode in ('selected','reference'):
                states = np.concatenate([f['labels'] for f in folds])
                np.testing.assert_array_equal(y,states[:,-1]==2)
                results[mode+'_horizons'] = [scores((states[:,j]==2).astype(int),p.mean(0)[:,j]) for j in range(3)]
            p = p[:,:,-1]
        if p.shape!=(len(SEEDS),len(y)):
            raise ValueError('Unmatched test stories')
        loss[mode] = losses(y,p.mean(0))
        results['metrics'][mode] = scores(y,p.mean(0))
        print(mode,results['metrics'][mode],np.round([losses(y,s).mean() for s in p],5))
    for a,b in [('selected','reference'),('hypergraph','separate'),('hybrid','recurrent'),
                ('recurrent','separate'),('hybrid','hypergraph'),('selected','summary'),
                *(('selected',k) for k in CONTROLS)]:
        delta = loss[a]-loss[b]
        # A month has too few calendar blocks for a useful weekly interval.
        comparison = paired(delta,ts) if len(indices)>1 else [round(float(delta.mean()),5)]
        results['comparisons'][a+'_'+b] = comparison
        print(a,b,comparison)
    return results


def subgroups(runs,screen):
    """Check difficult groups for the original two test quarters."""
    folder = screen/'unique'
    for task in ('expansion','label'):
        _,meta = load(folder,task)
        masks = {'no frequent':[], 'unseen host':[]}
        folds = []
        for i,fold in enumerate(PERIODS[:2]):
            r = read_fold(runs,'unique',task,i)
            train,_,test = partition(meta['cutoff'],fold)
            np.testing.assert_array_equal(r['ids'],meta['article_id'][test])
            ts,y,frequent,_ = control(folder,task,fold)
            np.testing.assert_array_equal(ts,r['cutoff'])
            np.testing.assert_array_equal(y,r['truth'])
            masks['no frequent'].append(~frequent)
            masks['unseen host'].append(~np.isin(meta['host'][test],meta['host'][train]))
            folds.append(r)
        for group,parts in masks.items():
            keep = np.concatenate(parts)
            y = np.concatenate([r['truth'] for r in folds])[keep]
            table = {}
            for mode in ('reference','selected','summary'):
                p = np.concatenate([r[mode].mean(0) for r in folds])[keep]
                table[mode] = scores(y,p if task=='label' else p[:,-1])
            print('Subset',task,group,len(y),int(y.sum()),table)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--runs',type=Path,default=PRIVATE/'history-v1')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    args = p.parse_args()
    subgroups(outside_repo(args.runs),outside_repo(args.screen))
    results = {c:{t:{key:report(outside_repo(args.runs),c,t,indices)
                     for key,indices in [('pilot',[0,1]),('july',[2])]}
                  for t in ('label','expansion')} for c in COHORTS}
    if args.publish:
        (ROOT/'web/history.js').write_text(
            '// Aggregate scores from research/evaluate_history.py\nexport default '+
            json.dumps(results,allow_nan=False,indent=2)+';\n')
