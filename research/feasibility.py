"""Size two prospective tasks using original tweets from the two raw archives.

Run with Python 3.11+ and 7-Zip 26 with an English listing. No user data is
written. One row per user and article, keeping the earliest observed share.
"""
import argparse
import csv
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

csv.field_size_limit(100_000_000)


def catalogue(folder):
    sources = {}
    index = {}
    conflicts = set()
    for path in sorted(folder.glob('*.csv')):
        if path.stem not in {'politifact_real', 'politifact_fake', 'gossipcop_real', 'gossipcop_fake'}:
            continue
        with path.open(newline='', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                story = row['id']
                if story in sources:
                    conflicts.add(story)
                sources[story] = path.stem
                for item in row['tweet_ids'].split('\t'):
                    if item.isdigit():
                        tid = int(item)
                        index[tid] = None if tid in index else story
    if len(set(sources.values())) != 4:
        raise ValueError('Expected all four FakeNewsNet CSVs')
    return sources, {tid: s for tid, s in index.items() if s and s not in conflicts}


def archive_files(z, path, folder):
    # Read the two streams in archive order, without extracting a directory tree.
    with subprocess.Popen([z, 'l', str(path)], stdout=subprocess.PIPE, text=True) as listing, \
         subprocess.Popen([z, 'x', '-so', str(path), folder], stdout=subprocess.PIPE) as data:
        for line in listing.stdout:
            if len(line) < 54 or line[20] != '.' or not line[53:].startswith(folder+'/'):
                continue
            size = int(line[26:38])
            raw = data.stdout.read(size)
            if len(raw) != size:
                raise ValueError('Archive stream ended prematurely')
            if size:
                yield Path(line[53:].strip()), raw
        if data.stdout.read(1) or data.wait() or listing.wait():
            raise RuntimeError('Archive listing or extraction did not match')


def tweets(z, path, folder):
    for name, raw in archive_files(z, path, folder):
        if name.parent.name == 'tweets':
            yield int(name.stem), raw


def observations(args):
    sources, lookup = catalogue(args.csv)
    first = defaultdict(dict)
    for archive, prefix in [('fakenewsnet_dataset', 'fakenewsnet_dataset/tweets'),
                            ('FakeNewsNet', 'FakeNewsNet/code/fakenewsnet_dataset')]:
        for tid, raw in tweets(args.zip, args.archives/(archive+'.7z'), prefix):
            story = lookup.pop(tid, None)
            if story is None:
                continue
            tweet = json.loads(raw)
            if int(tweet['id_str']) != tid:
                raise ValueError('Tweet ID and archive name differ')
            uid = int(tweet['user']['id_str'])
            ts = int(datetime.strptime(tweet['created_at'], '%a %b %d %H:%M:%S %z %Y').timestamp())
            times = first[story]
            times[uid] = min(ts, times.get(uid, ts))
    return sources, first


def describe(sources, first):
    history = Counter()
    counts = defaultdict(Counter)
    times = []
    for story, users in first.items():
        history.update(users.keys())
        shares = sorted((ts,uid) for uid,ts in users.items())
        times.append((shares[0][0], story, shares))
    print('Distinct users, stories, user-story pairs:',len(history),len(first),sum(history.values()))
    print('Users by minimum distinct story count:',{n:sum(v>=n for v in history.values()) for n in (1,2,3,5,10)})
    prior = Counter()
    # Only count user history strictly before the first observation of each story.
    events = sorted((ts,uid) for users in first.values() for uid,ts in users.items())
    pos = 0
    for start,story,shares in sorted(times):
        while pos<len(events) and events[pos][0]<start:
            prior[events[pos][1]] += 1
            pos += 1
        date = datetime.fromtimestamp(start,timezone.utc)
        block = str(date.year) if date.year>=2017 else 'through 2016'
        repeat = sum(prior[uid]>0 for _,uid in shares[:5])
        for key in ('all',sources[story],block,block+' '+sources[story]):
            c = counts[key]
            c['stories'] += 1
            c['5users'] += len(shares)>=5
            c['10users'] += len(shares)>=10
            if len(shares)>=5:
                c['5in24h'] += shares[4][0]-start<=86400
                c['5with1returning'] += repeat>=1
                c['5with3returning'] += repeat>=3
    fields = ['stories','5users','10users','5in24h','5with1returning','5with3returning']
    print('group',*fields,sep=',')
    for key,c in sorted(counts.items()):
        print(key,*(c[f] for f in fields),sep=',')
    # Each user contributes once per cutoff, on their first new-to-cohort story
    # in that quarter. Users with no past observations are omitted.
    by_user = defaultdict(list)
    for start,story,shares in times:
        for ts,uid in shares:
            by_user[uid].append((ts,start,story))
    print('2018 quarter,users,1-2 prior,3+ prior,stories,positive outcomes')
    for m in (1,4,7,10):
        cut = int(datetime(2018,m,1,tzinfo=timezone.utc).timestamp())
        end = int(datetime(2018+int(m==10),(m+2)%12+1,1,tzinfo=timezone.utc).timestamp())
        labels = Counter()
        sparse = 0
        for uid, rows in by_user.items():
            if len(rows)<2:
                continue
            n = sum(ts<cut for ts,_,_ in rows)
            if not n:
                continue
            nxt = min(((ts,story) for ts,start,story in rows if start>=cut and ts<end),default=None)
            if nxt:
                labels[nxt[1]] += 1
                sparse += n<=2
        print((m+2)//3,sum(labels.values()),sparse,sum(labels.values())-sparse,len(labels),
              sum(v for s,v in labels.items() if sources[s].endswith('_fake')),sep=',')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--archives',type=Path,required=True)
    parser.add_argument('--csv',type=Path,default=Path('../FakeNewsNet/dataset'))
    parser.add_argument('--zip',default='7z')
    describe(*observations(parser.parse_args()))
