"""Print the study's descriptive rate comparisons from the private graph."""
import argparse
import csv
import sys
from pathlib import Path

import duckdb

from audience import rates
from build import ROOT, outside_repo


def compare(folder):
    with duckdb.connect() as db:
        for name in ('articles', 'outcomes'):
            db.read_parquet(str(outside_repo(folder) / f'{name}.parquet')).create_view(name)
        result = db.execute("""
            SELECT source, verdict, strftime(epoch_ms(start_ts*1000),'%Y-%m') AS month,
                "returning", activity, breadth, outside_present, five_known, outside_in_five
            FROM outcomes JOIN articles USING(article_id) WHERE hours=24 AND eligible=1
        """)
        sample = []
        for source, label, month, count, activity, breadth, outside, known, five in result.fetchall():
            sample.append(dict(source=source, label=label, month=month, returning=count,
                               activity=activity.bit_length(), breadth=breadth.bit_length(),
                               outside_present=outside, five_known=known, outside_in_five=five))
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['source', 'target', 'strata', 'shared_strata', 'stories', 'sum_min_cell',
                     'fake_pct', 'real_pct'])
    for src in ('gossipcop', 'politifact'):
        records = [r for r in sample if r['source'] == src]
        for target in ('outside_present', 'outside_if_five', 'outside_in_five'):
            for attrs in [(), ('returning',), ('returning', 'month'),
                          ('returning', 'month', 'activity'), ('returning', 'month', 'breadth')]:
                writer.writerow([src, target, '+'.join(attrs) or 'none', *rates(records, target, attrs)])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--graph', type=Path, default=ROOT.parent / 'TwitterFakeNet-private/graph-v1')
    compare(p.parse_args().graph)
