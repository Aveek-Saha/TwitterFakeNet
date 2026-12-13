"""Compare fixed GPU ensembles on matched stories. Export aggregate metrics only."""
import argparse
import json
from pathlib import Path

import numpy as np

from architectures import DIRECT, HEADS, CONTROLS, CHECKS
from build import ROOT, outside_repo
from pairs import COHORTS
from pilot import FOLDS, SEEDS
from score import losses, paired, scores
from screen import PRIVATE


def evaluate(folder,reference,cohort,target):
    modes = DIRECT + (HEADS+CONTROLS+CHECKS if target=='expansion' else ())
    folds = []
    for i in range(len(FOLDS)):
        name = f'{cohort}-{target}-{i}.npz'
        with np.load(folder/name) as run, np.load(reference/name) as ref:
            for k in ('cutoff','truth'):
                np.testing.assert_array_equal(run[k],ref[k])
            np.testing.assert_array_equal(run['seeds'],SEEDS)
            current = dict(run)
            if target=='expansion':
                for group,keys in [('controls',CONTROLS),('checks',CHECKS)]:
                    with np.load(folder/f'{cohort}-{target}-{i}-{group}.npz') as extra:
                        for k in ('states','truth','cutoff','seeds','device','torch_version'):
                            np.testing.assert_array_equal(extra[k],run[k])
                        current.update({k:extra[k] for k in keys})
            folds.append(current)
    y,ts = [np.concatenate([f[k] for f in folds]) for k in ('truth','cutoff')]
    if np.any(np.diff(ts)<0):
        raise ValueError('Out-of-order predictions')
    result = dict(n=len(y),positive=int(y.sum()),metrics={},comparisons={})
    print(cohort,target,len(y),int(y.sum()),folds[0]['device'],folds[0]['torch_version'])
    loss = {}
    for mode in modes:
        raw = np.concatenate([f[mode] for f in folds],axis=1)
        if mode in HEADS+CONTROLS+CHECKS:
            if mode.endswith('transition') and (np.diff(raw,axis=-1)<-1e-6).any():
                raise ValueError('Non-monotone outside risk')
            raw = raw[:,:,-1]
        if raw.shape!=(len(SEEDS),len(y)) or not np.isfinite(raw).all() or raw.min()<0 or raw.max()>1:
            raise ValueError('Invalid predictions')
        mean = raw.mean(0)
        result['metrics'][mode] = scores(y,mean)
        loss[mode] = losses(y,mean)
        first = len(folds[0]['truth'])
        print(mode,result['metrics'][mode],'seeds',np.round([losses(y,s).mean() for s in raw],5),
              'quarters',np.round([loss[mode][:first].mean(),loss[mode][first:].mean()],5))
    comparisons = [('pairs',m) for m in DIRECT[:-1]]
    if target=='expansion':
        comparisons += [('transition','pairs'),('transition','independent'),('transition','temporal')]
        comparisons += [('transition','temporal_transition'),('transition','tabular_transition'),
                        ('temporal_transition','tabular_transition'),
                        ('temporal_transition','temporal_independent'),
                        ('tabular_transition','tabular_independent')]
        comparisons += [('transition',other) for other in CHECKS]
        states = np.concatenate([f['states'] for f in folds])
        y_time = (states==2).astype(int)
        np.testing.assert_array_equal(y_time[:,-1],y)
        result['horizons'] = {}
        forecasts = {m:np.concatenate([f[m] for f in folds],axis=1).mean(0) for m in HEADS+CONTROLS+CHECKS}
        for j,h in enumerate((1,6,24)):
            obs = y_time[:,j]
            d = {m:scores(obs,v[:,j]) for m,v in forecasts.items()}
            d['positive'] = int(obs.sum())
            d['difference'] = paired(losses(obs,forecasts['transition'][:,j])-
                                     losses(obs,forecasts['independent'][:,j]),ts)
            result['horizons'][h] = d
            print(h,'hours',d)
    for a,b in comparisons:
        delta = paired(loss[a]-loss[b],ts)
        print(a,'minus',b,delta)
        result['comparisons'][a+'_'+b] = delta
    return result


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--runs',type=Path,default=PRIVATE/'architectures-v1')
    p.add_argument('--reference',type=Path,default=PRIVATE/'pilot-v2')
    p.add_argument('--publish',action='store_true')
    args = p.parse_args()
    results = {c:{t:evaluate(outside_repo(args.runs),outside_repo(args.reference),c,t)
                  for t in ('label','expansion')} for c in COHORTS}
    if args.publish:
        (ROOT/'web/experiments.js').write_text(
            '// Aggregate scores from research/evaluate_architectures.py\nexport default '+
            json.dumps(results,allow_nan=False,indent=2)+';\n')
