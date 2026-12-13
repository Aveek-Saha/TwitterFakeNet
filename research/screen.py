"""Audit duplicates and test tweet/headline agreement without exporting text."""
import argparse
import html
import json
import os
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import duckdb

from build import ROOT, audience_table, family_keys, outside_repo

PRIVATE = ROOT.parent / 'TwitterFakeNet-private'
URL = re.compile(r'https?://\S+', re.I)
WORDS = re.compile(r'[^\W_]+')
STOP = set('a an and are as at be by for from has in is it of on or that the this to was with'.split())


def tokens(text):
    return set(WORDS.findall(URL.sub(' ', html.unescape(text or '')).casefold())) - STOP


def matches(title, tweet):
    """High-overlap sensitivity screen, not a semantic relevance label."""
    n = len(title.intersection(tokens(tweet)))
    return n >= 4 and 5 * n >= 3 * len(title)


def similar(titles):
    """IDs in pairs with >=80% token Jaccard, for titles with >=6 content words."""
    freq = Counter(w for words in titles.values() for w in words)
    index, flagged = defaultdict(list), set()
    for sid, words in titles.items():
        if len(words) < 6:
            continue
        # At most floor(n/5) tokens can be missing from a qualifying partner.
        rare = sorted(words, key=lambda w: (freq[w], w))[:1 + len(words)//5]
        for other in {s for w in rare for s in index[w]}:
            if 5 * len(words & titles[other]) >= 4 * len(words | titles[other]):
                flagged.update([sid, other])
        for w in words:
            index[w].append(sid)
    return flagged


def audit_articles(db):
    families, titles = defaultdict(list), {}
    for sid, group, url, title, verdict in db.execute(
            'SELECT article_id,family,url,headline,verdict FROM articles').fetchall():
        families[group].append((*family_keys(url, title)[1:], verdict))
        titles[sid] = tokens(title)
    conflicts = Counter()
    for group in families.values():
        if len({r[-1] for r in group}) < 2:
            continue
        same_url, same_title = [len(set(values)) == 1 and values[0] is not None
                                for values in list(zip(*group))[:2]]
        conflicts['url+title' if same_url and same_title else
                  'url' if same_url else 'title' if same_title else 'chain'] += 1
    print('Conflicts by common key', dict(conflicts))
    near = similar(titles)
    db.execute('CREATE TEMP TABLE near_ids(article_id VARCHAR)')
    if near:
        db.executemany('INSERT INTO near_ids VALUES (?)', [(s,) for s in sorted(near)])
    db.execute("""
        CREATE TEMP TABLE clean AS
        SELECT * FROM (SELECT * FROM articles QUALIFY count(*) OVER (PARTITION BY family)=1)
        ANTI JOIN near_ids USING(article_id)
    """)
    print('Singletons, near matches, retained', sum(len(g)==1 for g in families.values()),
          len(near), db.execute('SELECT count(*) FROM clean').fetchone()[0], flush=True)
    return titles


def lexical_index(archive, titles, file):
    with ZipFile(archive) as z, file.open('w') as f:
        for path in z.namelist():
            parts = path.split('/')
            if len(parts) != 3 or parts[2] != 'tweets.json' or parts[1] not in titles:
                continue
            sid = parts[1]
            for rows in json.loads(z.read(path)).values():
                for r in rows or []:
                    if not str(r.get('tweet_id')).isdecimal():
                        continue
                    text = (r.get('text') or '').strip()
                    print(sid, r['tweet_id'], int(bool(text)), int(matches(titles[sid], text)), sep='\t', file=f)


def run(graph, archive, out):
    out = outside_repo(out)
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp, duckdb.connect(config={'threads':4}) as db:
        work = Path(tmp)
        for table in ['articles', 'events']:
            db.read_parquet(str(outside_repo(graph) / f'{table}.parquet')).create_view(table)
        titles = audit_articles(db)
        lexical_index(archive, titles, work/'scores.tsv')
        db.execute("""CREATE TEMP TABLE scored AS
            SELECT article_id,event_id,max(has_text) has_text,max(lex_match) lex_match
            FROM read_csv(?, delim='\t',header=false,columns={'article_id':'VARCHAR',
                'event_id':'BIGINT','has_text':'INT','lex_match':'INT'})
            GROUP BY article_id,event_id""", [str(work/'scores.tsv')])
        (work/'scores.tsv').unlink()
        print('Source, label, original events, with text, lexical match')
        print(db.execute("""SELECT source,verdict,count(*),sum(has_text),sum(lex_match)
            FROM events JOIN articles USING(article_id) LEFT JOIN scored USING(article_id,event_id)
            WHERE kind='original' GROUP BY ALL ORDER BY 1,2""").fetchall(), flush=True)
        for name, cond in [('unique',''), ('lexical','JOIN scored USING(article_id,event_id) WHERE lex_match=1')]:
            folder = work/name
            folder.mkdir()
            db.execute(f"""CREATE TEMP TABLE shares AS
                SELECT article_id,user_id,min(ts) AS ts,first(event_id ORDER BY ts,event_id) AS event_id
                FROM (FROM events WHERE kind='original') JOIN clean USING(article_id) {cond}
                GROUP BY article_id,user_id""")
            audience_table(db, folder)
            for table, sql in [('articles','SELECT * FROM clean SEMI JOIN shares USING(article_id)'),
                               ('shares','FROM shares ORDER BY ts,event_id'),
                               ('outcomes','FROM outcomes ORDER BY cutoff,article_id,hours')]:
                db.execute(f'COPY ({sql}) TO ? (FORMAT parquet, COMPRESSION zstd)', [str(folder/(table+'.parquet'))])
            print(name, 'stories, pairs, reach 5, untied, eligible, outside at 24h')
            print(db.execute("""SELECT (SELECT count(distinct article_id) FROM shares),
                    (SELECT count(*) FROM shares),count(*),countif(boundary_tie=0),sum(eligible),sum(outside_present)
                    FROM outcomes WHERE hours=24""").fetchone(), flush=True)
            db.execute('DROP TABLE shares; DROP TABLE outcomes')
        work.rename(out)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--graph', type=Path, default=PRIVATE/'graph-v1')
    p.add_argument('--archive', type=Path, default=ROOT.parent/'FakeNewsNet-recovery/hf.zip')
    p.add_argument('--out', type=Path, default=PRIVATE/'screen-v1')
    run(**vars(p.parse_args()))
