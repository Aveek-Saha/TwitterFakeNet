"""Summarize private pilot predictions and an activity-based negative control."""
import argparse
import json
from pathlib import Path

import duckdb
import numpy as np
from sklearn.metrics import average_precision_score

from build import ROOT, outside_repo
from pilot import FOLDS, epoch, partition
from screen import PRIVATE


def control(folder, target, fold):
    """Rank accounts before validation. Use training rates by presence in the prefix."""
    with duckdb.connect() as db:
        for key in ('articles','shares','outcomes'):
            db.read_parquet(str(folder/f'{key}.parquet')).create_view(key)
        rows = db.execute("""
            WITH frequent AS (SELECT user_id FROM shares WHERE ts < ?
                GROUP BY user_id ORDER BY count(*) DESC,user_id LIMIT 10),
            first_five AS (SELECT * FROM shares
                QUALIFY row_number() OVER (PARTITION BY article_id ORDER BY ts,user_id)<=5),
            presence AS (SELECT article_id, count(frequent.user_id)>0 AS found
                FROM first_five LEFT JOIN frequent USING(user_id) GROUP BY article_id)
            SELECT cutoff,found,(verdict='fake')::INT AS label,outside_present AS expansion
            FROM presence JOIN articles USING(article_id) JOIN outcomes USING(article_id)
            WHERE source='gossipcop' AND hours=24 AND boundary_tie=0 AND (eligible=1 OR ?)
            ORDER BY cutoff,article_id""", [epoch(fold[0]),target=='label']).fetchnumpy()
    train, _, test = partition(rows['cutoff'], fold)
    flag = rows['found']
    y = rows[target]
    prob = [(1+y[train][flag[train]==k].sum())/(2+(flag[train]==k).sum()) for k in (False,True)]
    return rows['cutoff'][test], y[test], flag[test], np.where(flag[test],prob[1],prob[0])


def losses(y, p):
    p = np.clip(p.astype(float),1e-7,1-1e-7)
    return -y*np.log(p)-(1-y)*np.log1p(-p)


def scores(y,p):
    # Expected calibration error with 10 equal-width probability bins.
    bins = np.minimum((10*p).astype(int),9)
    ece = abs(np.bincount(bins,weights=y-p)).sum()/len(y)
    return [round(float(x),4) for x in
            [losses(y,p).mean(),average_precision_score(y,p),((y-p)**2).mean(),ece]]


def paired(delta, ts):
    # Monday-to-Sunday calendar blocks, resampled as units.
    _, idx, counts = np.unique((ts//86400+3)//7,return_inverse=True,return_counts=True)
    sums = np.bincount(idx,weights=delta)
    blocks = np.random.default_rng(41).integers(len(counts),size=(4000,len(counts)))
    reps = sums[blocks].sum(1)/counts[blocks].sum(1)
    return np.round([delta.mean(),*np.quantile(reps,[.025,.975])],5).tolist()


def summarize(screen, out, cohort, target):
    runs = []
    for i, fold in enumerate(FOLDS):
        with np.load(outside_repo(out)/f'{cohort}-{target}-{i}.npz') as z:
            r = dict(z)
        ts, y, flag, prob = control(outside_repo(screen)/cohort,target,fold)
        assert np.array_equal(ts,r['cutoff']) and np.array_equal(y,r['truth'])
        runs.append(dict(**r, frequent=flag, presence=prob))
    all_rows = {k:np.concatenate([r[k] for r in runs],axis=-1) for k in runs[0]}
    y, ts = all_rows.pop('truth'), all_rows.pop('cutoff')
    no_top = ~all_rows.pop('frequent')
    unseen = all_rows.pop('unseen')
    print(cohort, target, 'n, positives, no frequent account by class (0,1)',
          len(y), int(y.sum()), np.bincount(y[no_top].astype(int)).tolist())
    mean = {k:(v.mean(0) if v.ndim==2 else v) for k,v in all_rows.items()}
    print('Model   log loss, AP, Brier, ECE | log loss per quarter | single-seed losses')
    for k,v in mean.items():
        print(k, scores(y,v), [round(float(losses(r['truth'],r[k] if r[k].ndim==1 else r[k].mean(0)).mean()),4) for r in runs],
              [round(float(losses(y,p).mean()),4) for p in all_rows[k]] if all_rows[k].ndim==2 else '')
    for key in ('personal','graph','tabular','static','ordered','one_hop'):
        if key not in mean:
            continue
        print('temporal minus',key, paired(losses(y,mean['temporal'])-losses(y,mean[key]),ts))
    for title, mask in [('no frequent',no_top),('new host',unseen)]:
        print(title,mask.sum(),int(y[mask].sum()), {k:scores(y[mask], v[mask])[:2] for k,v in mean.items()})
    print()
    # Explicit public schema. No per-query fields or model files.
    return dict(n=len(y), positive=int(y.sum()),
                metrics={k:scores(y,v) for k,v in mean.items()},
                difference=paired(losses(y,mean['temporal'])-losses(y,mean['static']),ts))


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    p.add_argument('--out',type=Path,default=PRIVATE/'pilot-v2')
    p.add_argument('--publish',action='store_true',help='Generate aggregate web comparison')
    args = p.parse_args()
    results = {}
    for cohort in ('unique','lexical','removed'):
        for target in ('label','expansion'):
            results.setdefault(cohort,{})[target] = summarize(args.screen,args.out,cohort,target)
    if args.publish:
        if any('graph' not in result['metrics'] for group in results.values() for result in group.values()):
            raise ValueError('The original pilot publication includes --classic CPU references')
        (ROOT/'web/pilot.js').write_text('// Aggregate holdout metrics from research/score.py\nexport default ' +
                                         json.dumps(results,allow_nan=False,indent=2)+';\n')
