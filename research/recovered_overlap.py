"""Repeat the original overlap analysis with screened supplemental events."""
import csv
import sys
from pathlib import Path

from overlap_audit import host, report, rows
from recovery import catalog, earlier


def recovered(folder):
    labels, index = catalog(folder)
    seen = {}
    for path in ('FakeNewsNet.tsv', 'fakenewsnet_dataset.tsv'):
        with open(path) as f:
            for line in f:
                root, tid, uid, ts = map(int, line.split())
                if root == tid:
                    seen[tid] = (uid, ts)
    with open('candidate_originals.tsv') as f:
        for record in csv.DictReader(f, delimiter='\t'):
            tid = int(record['tweet_id'])
            if tid in seen or index[tid] != record['article_id']:
                raise ValueError('Unexpected duplicate or mismatch')
            seen[tid] = (int(record['user_id']), int(record['unix_seconds']))
    domains = {}
    for src in set(labels.values()) - {None}:
        with (folder / (src + '.csv')).open(newline='', encoding='utf8') as f:
            for record in csv.DictReader(f):
                domains[record['id']] = host(record['news_url'])
    return labels, earlier(seen, index, labels), domains


if __name__ == '__main__':
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else '../FakeNewsNet/dataset')
    report(list(rows(*recovered(folder))))
