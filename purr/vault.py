"""Private, consistent SQLite snapshots and one-time import into an empty world."""
import argparse, os, sqlite3
from contextlib import closing
from pathlib import Path
import server, storage

REQUIRED=('players','market','standings','region_supply','history','swaps','caravan','receipts')
TABLES=REQUIRED+('watches','banners','fellowships','fellowship_members','fellowship_invites','arena_matches','arena_seats','arena_queue','arena_rank_stats','arena_season_stats','arena_rank_games','arena_season_matches','arena_rank_log','rain_expeditions','rain_expedition_members','dam_water','contracts87','clans87','clan87_members','clan87_invites','team88_matches','team88_seats','team88_queue','arena_replay89','arena_replay89_members','trial89_codes','trial89_results','arena_watch89')

def source(path):
    return sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)

def validate(db):
    if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:
        raise ValueError('Database integrity check failed')
    names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not set(REQUIRED)<=names or names-set(TABLES)-{'item_types','sqlite_sequence'}:
        raise ValueError('Unexpected world schema')
    return names

def snapshot(src,dst):
    dst=Path(dst)
    os.close(os.open(dst,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
    try:
        with closing(source(src)) as db,closing(sqlite3.connect(dst)) as out:
            db.backup(out)
            validate(out)
    except BaseException:
        dst.unlink(missing_ok=True)
        raise

def restore(src,dst):
    with closing(source(src)) as db:
        db.execute('BEGIN')
        names=validate(db)
        with storage.database(dst) as target:
            target.execute('BEGIN IMMEDIATE')
            for name in TABLES:
                if target.execute('SELECT 1 FROM '+name+' LIMIT 1').fetchone():
                    raise ValueError('Target world is not empty')
            for name in TABLES:
                if name not in names:continue
                rows=db.execute('SELECT * FROM '+name)
                cols=target.execute('SELECT * FROM '+name+' LIMIT 0').description
                if [x[0] for x in rows.description]!=[x[0] for x in cols]:
                    raise ValueError('Column mismatch')
                query='INSERT INTO '+name+' VALUES ('+','.join(['?']*len(cols))+')'
                for row in rows:target.execute(query,row)
                if target.execute('SELECT COUNT(*) FROM '+name).fetchone()!=db.execute('SELECT COUNT(*) FROM '+name).fetchone():
                    raise ValueError('Incomplete import')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['snapshot','restore'])
    p.add_argument('file',type=Path)
    args=p.parse_args()
    if args.action=='snapshot':
        if storage.URL:p.error('For PostgreSQL use pg_dump')
        snapshot(server.DB,args.file)
    else:restore(args.file,server.DB)
    print('OK')
