"""Build private local event indices from the original archives for recovery."""
import argparse
import json
from pathlib import Path

from feasibility import archive_files
from index_mirror import stamp


def scan(args):
    for name, prefixes in [('FakeNewsNet', ['FakeNewsNet/code/fakenewsnet_dataset']),
                           ('fakenewsnet_dataset', ['fakenewsnet_dataset/retweets',
                                                    'fakenewsnet_dataset/tweets'])]:
        archive = args.archives / (name + '.7z')
        with open(name + '.tsv', 'x') as out, open(name + '.articles', 'x') as articles:
            for prefix in prefixes:
                for path, raw in archive_files(args.zip, archive, prefix):
                    if path.name == 'news content.json':
                        d = json.loads(raw)
                        print('_'.join(path.parts[-4:-2]), path.parent.name,
                              len((d.get('text') or '').strip()), d.get('publish_date'),
                              sep='\t', file=articles)
                        continue
                    kind = path.parent.name
                    if kind not in {'tweets', 'retweets'}:
                        continue
                    d = json.loads(raw)
                    root = int(path.stem)
                    if kind == 'tweets':
                        if int(d['id']) != root:
                            raise ValueError('Tweet ID mismatch')
                        events = [d]
                    else:
                        events = d.get('retweets', []) if isinstance(d, dict) else d
                    for event in events:
                        if isinstance(event, dict) and 'id' in event:
                            print(root, event['id'], event['user']['id'], stamp(event['created_at']),
                                  sep='\t', file=out)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--archives', type=Path, required=True)
    p.add_argument('--zip', default='7z')
    scan(p.parse_args())
