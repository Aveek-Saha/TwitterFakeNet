"""Align network forecasts with earlier runs. Export only aggregate comparisons."""
import argparse
import json
from pathlib import Path

import numpy as np

from build import ROOT, outside_repo
from history_models import PERIODS
from network_models import MODES
from pairs import COHORTS
from pilot import SEEDS, epoch
from score import losses, paired, scores
from screen import PRIVATE

CONTRASTS = [('blind','previous'),('local','blind'),('walk','local'),('community','local'),
             ('both','local'),('both','blind'),('both','previous'),('coverage','both'),
             ('degree','coverage'),('follow','both'),('follow','degree'),('follow','random')]


def read_fold(runs,history,cohort,target,i):
    name = f'{cohort}-{target}-{i}.npz'
    with np.load(runs/name) as f, np.load(history/name) as old:
        r = dict(f)
        for key in ('ids','truth','cutoff','seeds','labels','device'):
            np.testing.assert_array_equal(r[key],old[key])
        r['previous'] = old['summary' if target=='label' else 'recurrent']
        r['reference'] = old['reference']
    np.testing.assert_array_equal(r['seeds'],SEEDS)
    _,start,end = PERIODS[i]
    ts = r['cutoff']
    if str(r['device'])!='cuda' or not ((ts>=epoch(start)) & (ts<epoch(end)) & (r['cuts']<=ts)).all():
        raise ValueError('Invalid run metadata')
    return r


def report(runs,history,cohort,target,indices):
    folds = [read_fold(runs,history,cohort,target,i) for i in indices]
    def join(key,axis=0):
        return np.concatenate([r[key] for r in folds],axis=axis)
    ids,ts,y = map(join,('ids','cutoff','truth'))
    if len(set(ids))!=len(ids) or (np.diff(ts)<0).any():
        raise ValueError('Duplicated or misordered test stories')
    flags = join('observed').astype(bool)
    owners = flags[:,:,0].sum(1)
    stats = dict(slots=int(owners.sum()),incoming=int(flags[:,:,2].sum()),
                 any=int((owners>0).sum()),multiple=int((owners>=2).sum()),all=int((owners==5).sum()),
                 connected=int(join('direct').any(1).sum()),early=int((join('cuts')<1483228800).sum()))
    result = dict(n=len(y),positive=int(y.sum()),coverage=stats,metrics={},comparisons={})
    print(cohort,target,indices,len(y),int(y.sum()),stats)
    loss = {}
    for mode in ('reference','previous',*MODES):
        p = join(mode,1)
        if not np.isfinite(p).all() or p.min()<0 or p.max()>1:
            raise ValueError('Invalid probability')
        if target=='expansion':
            if np.any(np.diff(p,axis=2)<-1e-6):
                raise ValueError('Outside probability declined')
            np.testing.assert_array_equal(y,join('labels')[:,-1]==2)
            p = p[:,:,-1]
        if p.shape!=(len(SEEDS),len(y)):
            raise ValueError('Unmatched test stories')
        loss[mode] = losses(y,p.mean(0))
        result['metrics'][mode] = scores(y,p.mean(0))
        print(mode,result['metrics'][mode],np.round([losses(y,s).mean() for s in p],5))
    for a,b in CONTRASTS:
        delta = loss[a]-loss[b]
        comparison = paired(delta,ts) if len(indices)>1 else [round(float(delta.mean()),5)]
        result['comparisons'][a+'_'+b] = comparison
        print(a,b,comparison)
    for mask in (owners==0,owners>0,owners>=2):
        if mask.sum()>=100:
            print('By coverage',int(mask.sum()),{m:round(float(loss[m][mask].mean()),5)
                                               for m in ('both','degree','random','follow')})
    return result


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--runs',type=Path,default=PRIVATE/'network-v1')
    p.add_argument('--history',type=Path,default=PRIVATE/'history-v1')
    p.add_argument('--publish',action='store_true')
    args = p.parse_args()
    results = {c:{t:{key:report(outside_repo(args.runs),outside_repo(args.history),c,t,indices)
                    for key,indices in [('pilot',[0,1]),('july',[2])]}
                  for t in ('label','expansion')} for c in COHORTS}
    if args.publish:
        (ROOT/'web/networkScores.js').write_text(
            '// Aggregate scores from research/evaluate_network.py\nexport default '+
            json.dumps(results,allow_nan=False,indent=2)+';\n')
