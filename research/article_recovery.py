"""Compare candidate texts and raw date fields without selecting a preferred date."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path


def date_value(s):
    return None if s in ('', 'None', 'null') or not float(s) else float(s)


def indexed(path):
    with open(path) as f:
        return {(label, sid): (int(n), date_value(d))
                for label, sid, n, d in csv.reader(f, delimiter='\t')}


def fork_content(folder):
    for path in folder.glob('*/*/*/news content.json'):
        record = json.loads(path.read_bytes())
        yield ('_'.join(path.parts[-4:-2]), path.parent.name), (
            len((record.get('text') or '').strip()), date_value(str(record.get('publish_date'))))


def compare(folder):
    base = indexed('FakeNewsNet.articles')
    extras = {'Ahren09': indexed('mirror.articles'), 'CaioBrighenti': dict(fork_content(folder))}
    if not extras['CaioBrighenti']:
        raise ValueError('Expected the folder containing gossipcop and politifact subfolders')
    texts, longer, dates = set(), set(), set()
    with open('candidate_articles.tsv', 'w') as out:
        print('source', 'label', 'article_id', 'chars', 'missing_body', 'raw_date', 'missing_date',
              sep='\t', file=out)
        for src, records in extras.items():
            offsets = Counter()
            for key, (length, date) in records.items():
                old_length, old_date = base.get(key, (0, None))
                if old_date and date:
                    offsets[round((old_date - date) / 3600, 2)] += 1
                if length and not old_length:
                    texts.add(key)
                    if length >= 200:
                        longer.add(key)
                if date and not old_date:
                    dates.add(key)
                if (length and not old_length) or (date and not old_date):
                    print(src, *key, length, int(not old_length), date, int(not old_date),
                          sep='\t', file=out)
            print(src, len(records), 'common date offsets in hours', offsets.most_common(5))
    print('Additional bodies', len(texts), 'at least 200 characters', len(longer),
          'additional raw date fields', len(dates))


if __name__ == '__main__':
    compare(Path(sys.argv[1]))
