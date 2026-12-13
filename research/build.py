"""Turn local indices into a private temporal graph. Run from the repository root."""
import argparse
import csv
import json
import os
import tempfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

import duckdb
from audience import audit
from recovery import catalog

ROOT = Path(__file__).resolve().parents[1]


def outside_repo(folder):
    folder = folder.resolve()
    if folder.is_relative_to(ROOT):
        raise ValueError('Graph artifacts belong outside the Git checkout')
    return folder


def family_keys(url, title):
    """Conservative keys for grouping duplicates. Preserve meaningful query strings."""
    try:
        u = urlsplit(url if '://' in url else '//' + url.lstrip('/'))
        host = (u.hostname or '').lower().removeprefix('www.')
        query = sorted((k, v) for k, v in parse_qsl(u.query, keep_blank_values=True)
                       if not k.lower().startswith('utm_') and k.lower() not in ('fbclid', 'gclid'))
        path = u.path.rstrip('/')
        canonical = (host, path, urlencode(query)) if host and (path or query) else None
    except ValueError:
        host, canonical = '', None
    headline = ' '.join(title.casefold().split())
    return host, canonical, headline if len(headline) >= 40 else None


def metadata(folder, labels):
    records, parent, owner = {}, {}, {}

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for stem in sorted(set(labels.values()) - {None}):
        with (folder / (stem + '.csv')).open(newline='', encoding='utf8') as f:
            for r in csv.DictReader(f):
                sid = r['id']
                if not labels[sid]:
                    continue
                host, url, title = family_keys(r['news_url'], r['title'])
                parent[sid] = sid
                for key in (url, title):
                    if key:
                        a, b = root(sid), root(owner.setdefault(key, sid))
                        parent[max(a, b)] = min(a, b)
                records[sid] = (*stem.split('_'), host, r['title'], r['news_url'])
    return [(sid, root(sid), *row) for sid, row in records.items()]


def ingest(db, inputs, folder, work):
    labels, links = catalog(folder)
    with (work / 'links.tsv').open('w') as f:
        for tid, sid in links.items():
            if sid and labels[sid]:
                print(tid, sid, sep='\t', file=f)
    del links
    db.execute("""CREATE TEMP TABLE catalog(article_id VARCHAR, family VARCHAR, source VARCHAR,
               verdict VARCHAR, host VARCHAR, headline VARCHAR, url VARCHAR)""")
    db.executemany('INSERT INTO catalog VALUES (?, ?, ?, ?, ?, ?, ?)', metadata(folder, labels))
    db.execute("""CREATE TEMP TABLE links AS SELECT * FROM read_csv(?, header=false, delim='\t',
               columns={'tid':'BIGINT', 'article_id':'VARCHAR'})""", [str(work / 'links.tsv')])
    (work / 'links.tsv').unlink()
    for name, filename in [('older', 'FakeNewsNet'), ('newer', 'fakenewsnet_dataset')]:
        db.execute(f"""CREATE TEMP TABLE {name} AS SELECT DISTINCT * FROM read_csv(?, header=false,
                   delim='\t', columns={{'root':'BIGINT','event_id':'BIGINT','user_id':'BIGINT','ts':'BIGINT'}})""",
                   [str(inputs / (filename + '.tsv'))])
    for name in ['originals', 'r', 'c']:
        db.execute(f"""CREATE TEMP TABLE extra_{name} AS SELECT * FROM read_csv(?, header=true,
                   delim='\t', all_varchar=true)""", [str(inputs / f'candidate_{name}.tsv')])
    assemble(db)


def assemble(db):
    db.execute("""
        CREATE TEMP TABLE local_events AS
            SELECT *, '2022' AS provenance FROM newer
            UNION ALL SELECT older.*, '2021' FROM older ANTI JOIN newer USING(event_id);
        CREATE TEMP TABLE originals AS
            SELECT event_id, root, user_id, ts, article_id, provenance
            FROM local_events JOIN links ON root=tid WHERE root=event_id
            UNION ALL
            SELECT tid, tid, user_id::BIGINT, unix_seconds::BIGINT, links.article_id, source
            FROM extra_originals JOIN links ON links.article_id=extra_originals.article_id AND tid=tweet_id::BIGINT;
    """)
    db.execute("""
        CREATE TEMP TABLE responses AS
            SELECT event_id, root, user_id, ts, 'retweet' AS kind, provenance, NULL::VARCHAR AS expected
            FROM local_events WHERE root<>event_id
            UNION ALL SELECT event_id::BIGINT, catalog_tweet_id::BIGINT, user_id::BIGINT,
                unix_seconds::BIGINT, 'retweet', 'mirror', article_id FROM extra_r
            UNION ALL SELECT event_id::BIGINT, catalog_tweet_id::BIGINT, user_id::BIGINT,
                unix_seconds::BIGINT, 'reply', 'mirror', article_id FROM extra_c;
        CREATE TEMP TABLE events AS
            SELECT event_id, root, user_id, ts, article_id, 'original' AS kind, provenance FROM originals
            UNION ALL SELECT r.event_id, r.root, r.user_id, r.ts, o.article_id, r.kind, r.provenance
            FROM responses r JOIN originals o ON r.root=o.event_id
            WHERE r.ts>=o.ts AND (r.expected IS NULL OR r.expected=o.article_id);
        CREATE TEMP TABLE shares AS
            SELECT article_id, user_id, min(ts) AS ts, first(event_id ORDER BY ts,event_id) AS event_id FROM originals GROUP BY article_id,user_id;
        CREATE TEMP TABLE articles AS
            SELECT * FROM catalog SEMI JOIN shares USING(article_id);
    """)
    for query in [
        'SELECT count(*)-count(DISTINCT event_id) FROM events',
        'SELECT count(*) FROM events WHERE event_id<=0 OR user_id<=0 OR ts<=0 OR user_id IS NULL OR ts IS NULL',
        'SELECT count(*) FROM events ANTI JOIN articles USING(article_id)',
        'SELECT (SELECT count(*) FROM extra_originals)-count(*) FROM originals WHERE provenance NOT IN (\'2021\',\'2022\')',
        'SELECT (SELECT count(*) FROM extra_c)+(SELECT count(*) FROM extra_r)-count(*) FROM events WHERE kind<>\'original\' AND provenance=\'mirror\'',
    ]:
        if db.execute(query).fetchone()[0]:
            raise ValueError('Graph integrity check failed ' + query)


def audience_table(db, work):
    first = defaultdict(dict)
    labels = dict(db.execute("SELECT article_id, source||'_'||verdict FROM articles").fetchall())
    reader = db.execute("SELECT article_id,user_id,ts FROM shares")
    while rows := reader.fetchmany(50000):
        for sid, uid, t in rows:
            first[sid][uid] = t
    with (work / 'outcomes.tsv').open('w') as f:
        audit(labels, first, writer=csv.writer(f, delimiter='\t', lineterminator='\n'))
    db.execute("CREATE TEMP TABLE outcomes AS SELECT * FROM read_csv(?, delim='\t', header=true)",
               [str(work / 'outcomes.tsv')])
    (work / 'outcomes.tsv').unlink()


def build(inputs, folder, out):
    out = outside_repo(out)
    if out.exists():
        raise FileExistsError('Choose a new output directory for each build')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp)
        with duckdb.connect(config={'threads':4, 'memory_limit':'4GB', 'temp_directory':str(work / 'spill')}) as db:
            ingest(db, inputs, folder, work)
            print('Graph integrity checks passed', flush=True)
            audience_table(db, work)
            counts = {}
            for name, order in [('articles','article_id'), ('events','ts,event_id'),
                                ('shares','ts,event_id'), ('outcomes','cutoff,article_id,hours')]:
                counts[name] = db.execute(f'SELECT count(*) FROM {name}').fetchone()[0]
                db.execute(f"COPY (SELECT * FROM {name} ORDER BY {order}) TO ? (FORMAT parquet, COMPRESSION zstd)",
                           [str(work / (name + '.parquet'))])
            counts['types'] = dict(db.execute("SELECT kind,count(*) FROM events GROUP BY kind").fetchall())
            counts['dropped_responses'] = db.execute('SELECT count(*) FROM responses').fetchone()[0] - sum(
                counts['types'][k] for k in ('retweet','reply'))
            print(counts)
        (work / 'manifest.json').write_text(json.dumps(counts, indent=2))
        work.rename(out)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--inputs', type=Path, default=ROOT.parent / 'FakeNewsNet-recovery')
    p.add_argument('--catalog', type=Path, default=ROOT.parent / 'FakeNewsNet/dataset')
    p.add_argument('--out', type=Path, default=ROOT.parent / 'TwitterFakeNet-private/graph-v1')
    args = p.parse_args()
    build(args.inputs, args.catalog, args.out)
