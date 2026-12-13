"""Stream the Ahren09 release into private, local comparison tables.

Run in a separate directory containing fake_news_data.zip (or pass the path).
No profile fields or text are copied into the index.
"""
import json
import sys
from collections import Counter
from datetime import datetime
from zipfile import ZipFile


def stamp(value):
    if str(value).isdecimal():
        return int(value)
    return int(datetime.strptime(value, '%a %b %d %H:%M:%S %z %Y').timestamp())


def scan(archive):
    counts = Counter()
    with ZipFile(archive) as z, open('mirror.tsv', 'x') as events, open('mirror.articles', 'x') as articles:
        for path in z.namelist():
            parts = path.split('/')
            if len(parts) != 3 or parts[2] not in {'news_article.json', 'tweets.json', 'retweets.json', 'replies.json'}:
                continue
            src, sid, kind = parts
            try:
                data = json.loads(z.read(path))
            except (ValueError, UnicodeDecodeError):
                counts[kind + '_invalid'] += 1
                continue
            if kind == 'news_article.json':
                print(src, sid, len((data.get('text') or '').strip()), data.get('publish_date'), sep='\t', file=articles)
                continue
            for parent, values in data.items():
                for row in values or []:
                    try:
                        if kind == 'tweets.json':
                            code, tid, uid = 't', int(row['tweet_id']), int(row['user_id'])
                            root = tid
                        elif kind == 'replies.json':
                            code, tid, uid = 'c', int(row['id']), int(row['user_id'])
                            root = int(parent)
                        else:
                            code, tid, uid = 'r', int(row['id_str']), int(row['user']['id_str'])
                            root = int(parent)
                            if int(row['retweeted_status']['id_str']) != root:
                                counts['root_mismatch'] += 1
                                continue
                        ts = stamp(row['created_at'])
                    except (KeyError, ValueError, TypeError, OverflowError):
                        counts[kind + '_bad_event'] += 1
                        continue
                    counts[code] += 1
                    print(code, sid, root, tid, uid, ts, sep='\t', file=events)
    print(counts)


if __name__ == '__main__':
    scan(sys.argv[1] if len(sys.argv) > 1 else 'fake_news_data.zip')
