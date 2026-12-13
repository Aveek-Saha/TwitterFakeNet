"""Replay the graph without ten high-volume accounts selected before validation."""
import argparse
import os
import tempfile
from pathlib import Path

import duckdb

from build import outside_repo, audience_table
from neighborhoods import extract
from screen import PRIVATE


def replay(screen):
    screen = outside_repo(screen)
    dest = screen/'removed'
    if dest.exists():
        raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=screen) as tmp, duckdb.connect(config={'threads':4}) as db:
        folder = Path(tmp)
        for table in ['articles','shares']:
            db.read_parquet(str(screen/'unique'/f'{table}.parquet')).create_view('full_'+table)
        db.execute("""
            CREATE TEMP TABLE frequent AS SELECT user_id FROM full_shares
            WHERE ts < epoch('2017-11-01'::DATE)
            GROUP BY user_id ORDER BY count(*) DESC,user_id LIMIT 10;
            CREATE TEMP TABLE shares AS FROM full_shares ANTI JOIN frequent USING(user_id);
            CREATE TEMP TABLE articles AS FROM full_articles SEMI JOIN shares USING(article_id)
        """)
        audience_table(db,folder)
        for name in ['articles','shares','outcomes']:
            db.execute(f'COPY {name} TO ? (FORMAT parquet, COMPRESSION zstd)',[str(folder/f'{name}.parquet')])
        folder.rename(dest)
    extract(dest)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('--screen',type=Path,default=PRIVATE/'screen-v1')
    replay(p.parse_args().screen)
