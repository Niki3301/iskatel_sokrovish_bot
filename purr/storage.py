"""SQLite in development, PostgreSQL when DATABASE_URL is configured."""
from contextlib import contextmanager, closing
from threading import Lock, BoundedSemaphore
import os, sqlite3

URL=os.getenv('DATABASE_URL')
catalog={}
def seed(conn):
    if not catalog or conn.execute('SELECT COUNT(*) FROM item_types').fetchone()[0]:return
    for slot,names in catalog.items():
        for i,name in enumerate(names,1):
            conn.execute('INSERT INTO item_types VALUES (?,?,?) ON CONFLICT DO NOTHING',(slot,i,name))

schema=(
    'CREATE TABLE IF NOT EXISTS banners (period INTEGER,actor TEXT,team INTEGER,score INTEGER,claimed INTEGER,PRIMARY KEY(period,actor))',
    'CREATE TABLE IF NOT EXISTS watches (zone TEXT PRIMARY KEY,period BIGINT NOT NULL,score INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS receipts (id TEXT PRIMARY KEY,actor TEXT NOT NULL,product TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS caravan (day INTEGER,actor TEXT,zone TEXT,claimed INTEGER,PRIMARY KEY(day,actor))',
    'CREATE INDEX IF NOT EXISTS caravan_region ON caravan(day,zone)',
    'CREATE TABLE IF NOT EXISTS swaps (first_id TEXT PRIMARY KEY,second_id TEXT UNIQUE NOT NULL,details TEXT NOT NULL,expires BIGINT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS item_types (slot TEXT, ordinal INTEGER,name TEXT NOT NULL, PRIMARY KEY(slot,ordinal))',
    'CREATE TABLE IF NOT EXISTS history (id TEXT PRIMARY KEY, actor TEXT NOT NULL, details TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS region_supply (zone TEXT PRIMARY KEY, balance INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS standings (id TEXT PRIMARY KEY, name TEXT NOT NULL, rating INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS fellowships (id TEXT PRIMARY KEY,run_id TEXT,step INTEGER NOT NULL,marks TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS fellowship_members (actor TEXT PRIMARY KEY,group_id TEXT NOT NULL,seat INTEGER NOT NULL)',
    'CREATE INDEX IF NOT EXISTS fellowship_roster ON fellowship_members(group_id,seat)',
    'CREATE TABLE IF NOT EXISTS fellowship_invites (recipient TEXT,sender TEXT,expires DOUBLE PRECISION NOT NULL,PRIMARY KEY(recipient,sender))',
    'CREATE TABLE IF NOT EXISTS arena_matches (id TEXT PRIMARY KEY,details TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_match_expiry ON arena_matches(expires)',
    'CREATE TABLE IF NOT EXISTS arena_seats (actor TEXT PRIMARY KEY,match_id TEXT NOT NULL,seat INTEGER NOT NULL,UNIQUE(match_id,seat))',
    'CREATE TABLE IF NOT EXISTS arena_queue (actor TEXT PRIMARY KEY,joined DOUBLE PRECISION NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_queue_order ON arena_queue(joined,actor)',
    'CREATE INDEX IF NOT EXISTS arena_queue_expiry ON arena_queue(expires,actor)',
    'CREATE TABLE IF NOT EXISTS arena_rank_stats (actor TEXT PRIMARY KEY,name TEXT NOT NULL,score INTEGER NOT NULL,games INTEGER NOT NULL,wins INTEGER NOT NULL,draws INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS arena_season_stats (season TEXT NOT NULL,actor TEXT NOT NULL,name TEXT NOT NULL,score INTEGER NOT NULL,games INTEGER NOT NULL,wins INTEGER NOT NULL,draws INTEGER NOT NULL,PRIMARY KEY(season,actor))',
    'CREATE INDEX IF NOT EXISTS arena_season_board ON arena_season_stats(season,score,actor)',
    'CREATE INDEX IF NOT EXISTS arena_season_actor ON arena_season_stats(actor,season)',
    'CREATE TABLE IF NOT EXISTS arena_season_matches (match_id TEXT PRIMARY KEY,season TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS arena_rank_games (id TEXT PRIMARY KEY,first_id TEXT NOT NULL,second_id TEXT NOT NULL,day INTEGER NOT NULL,ended DOUBLE PRECISION NOT NULL,map TEXT NOT NULL,reason TEXT NOT NULL,counted INTEGER NOT NULL,note TEXT NOT NULL,turns INTEGER NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_rank_pairs ON arena_rank_games(first_id,second_id,day,counted)',
    'CREATE TABLE IF NOT EXISTS arena_rank_log (match_id TEXT,actor TEXT,opponent TEXT NOT NULL,outcome TEXT NOT NULL,delta INTEGER NOT NULL,score INTEGER NOT NULL,advice TEXT NOT NULL,PRIMARY KEY(match_id,actor))',
    'CREATE INDEX IF NOT EXISTS arena_rank_history ON arena_rank_log(actor,match_id)',
    'CREATE TABLE IF NOT EXISTS rain_expeditions (id TEXT PRIMARY KEY,details TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS rain_exp_expiry ON rain_expeditions(expires)',
    'CREATE TABLE IF NOT EXISTS rain_expedition_members (actor TEXT PRIMARY KEY,run_id TEXT NOT NULL,seat INTEGER NOT NULL,UNIQUE(run_id,seat))',
    'CREATE TABLE IF NOT EXISTS dam_water (id INTEGER PRIMARY KEY CHECK(id=1),revision INTEGER NOT NULL CHECK(revision>=1))',
    'CREATE TABLE IF NOT EXISTS players (token TEXT PRIMARY KEY,state TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS contracts87 (id TEXT PRIMARY KEY,buyer TEXT NOT NULL,maker TEXT,buyer_name TEXT NOT NULL,maker_name TEXT,recipe TEXT NOT NULL,dest TEXT NOT NULL,price INTEGER NOT NULL CHECK(price>=5 AND price<=200),status TEXT NOT NULL,rev INTEGER NOT NULL,due DOUBLE PRECISION NOT NULL,created DOUBLE PRECISION NOT NULL,nonce TEXT NOT NULL,UNIQUE(buyer,nonce))',
    'CREATE INDEX IF NOT EXISTS contracts87_board ON contracts87(status,due,created)',
    'CREATE INDEX IF NOT EXISTS contracts87_buyer ON contracts87(buyer,status)',
    'CREATE INDEX IF NOT EXISTS contracts87_maker ON contracts87(maker,status)',
    'CREATE TABLE IF NOT EXISTS clans87 (id TEXT PRIMARY KEY,name TEXT NOT NULL,slug TEXT UNIQUE NOT NULL,stock INTEGER NOT NULL CHECK(stock>=0 AND stock<=60),projects TEXT NOT NULL,rev INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS clan87_members (actor TEXT PRIMARY KEY,clan TEXT NOT NULL,role TEXT NOT NULL,joined DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS clan87_roster ON clan87_members(clan,joined)',
    'CREATE TABLE IF NOT EXISTS clan87_invites (recipient TEXT NOT NULL,clan TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL,PRIMARY KEY(recipient,clan))',
    'CREATE TABLE IF NOT EXISTS team88_matches (id TEXT PRIMARY KEY,details TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS team88_match_expiry ON team88_matches(expires)',
    'CREATE TABLE IF NOT EXISTS team88_seats (actor TEXT PRIMARY KEY,match_id TEXT NOT NULL,seat INTEGER NOT NULL,UNIQUE(match_id,seat))',
    'CREATE TABLE IF NOT EXISTS team88_queue (actor TEXT PRIMARY KEY,joined DOUBLE PRECISION NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS team88_queue_order ON team88_queue(joined,actor)',
    'CREATE TABLE IF NOT EXISTS arena_replay89 (id TEXT PRIMARY KEY,ended DOUBLE PRECISION NOT NULL,payload TEXT NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_replay89_expiry ON arena_replay89(ended)',
    'CREATE TABLE IF NOT EXISTS arena_replay89_members (replay TEXT NOT NULL,actor TEXT NOT NULL,seat INTEGER NOT NULL,PRIMARY KEY(replay,actor))',
    'CREATE INDEX IF NOT EXISTS arena_replay89_actor ON arena_replay89_members(actor,replay)',
    'CREATE TABLE IF NOT EXISTS trial89_codes (id TEXT PRIMARY KEY,creator TEXT NOT NULL,settings TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS trial89_code_author ON trial89_codes(creator,expires)',
    'CREATE INDEX IF NOT EXISTS trial89_code_expiry ON trial89_codes(expires)',
    'CREATE TABLE IF NOT EXISTS trial89_results (week INTEGER NOT NULL,actor TEXT NOT NULL,name TEXT NOT NULL,turns INTEGER NOT NULL,hp INTEGER NOT NULL,PRIMARY KEY(week,actor))',
    'CREATE INDEX IF NOT EXISTS trial89_board ON trial89_results(week,turns,hp)',
    'CREATE TABLE IF NOT EXISTS arena_watch89 (match_id TEXT PRIMARY KEY,code TEXT UNIQUE NOT NULL,details TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_watch89_expiry ON arena_watch89(expires)',
    'CREATE TABLE IF NOT EXISTS market (id TEXT PRIMARY KEY,seller TEXT NOT NULL,item TEXT NOT NULL,price INTEGER NOT NULL)'
)
pool=None
init_lock=Lock()
slots=BoundedSemaphore(6)

class Postgres:
    def __init__(self,conn):self.conn=conn
    def execute(self,sql,params=()):
        # Match SQLite's single-writer transactions, including multi-player trades.
        if sql=='BEGIN IMMEDIATE':
            sql='SELECT pg_advisory_xact_lock(3091001)'
        cursor=self.conn.cursor()
        cursor.execute(sql.replace('?','%s'),params)
        return cursor

def postgres_pool():
    global pool
    with init_lock:
        if pool is None:
            from psycopg2.pool import ThreadedConnectionPool
            candidate=ThreadedConnectionPool(1,6,URL,connect_timeout=10)
            conn=candidate.getconn()
            try:
                with conn:
                    Postgres(conn).execute('BEGIN IMMEDIATE')
                    # Managed production schema is provisioned by a separate owner.
                    if Postgres(conn).execute("SELECT has_schema_privilege('public','CREATE')").fetchone()[0]:
                        for sql in schema:Postgres(conn).execute(sql)
                    else:
                        for sql in schema:
                            if sql.startswith('CREATE TABLE'):
                                Postgres(conn).execute('SELECT 1 FROM '+sql.split()[5]+' LIMIT 0')
                    seed(Postgres(conn))
            except Exception:
                candidate.closeall()
                raise
            candidate.putconn(conn)
            pool=candidate
        return pool

@contextmanager
def database(path):
    if not URL:
        with closing(sqlite3.connect(path,timeout=10)) as conn,conn:
            if conn.execute("PRAGMA user_version").fetchone()[0]<17:
                with init_lock,conn:
                    conn.execute('BEGIN IMMEDIATE')
                    for sql in schema:conn.execute(sql)
                    seed(conn)
                    conn.execute("PRAGMA user_version=17")
            yield conn
        return
    with slots:
        current=postgres_pool()
        conn=current.getconn()
        try:
            # Cold starts can invalidate an idle connection. Retry only before handing it to a caller.
            try:
                with conn:Postgres(conn).execute('SELECT 1')
            except Exception:
                current.putconn(conn,close=True)
                conn=None
                conn=current.getconn()
            with conn:yield Postgres(conn)
        finally:
            if conn is not None:current.putconn(conn,close=bool(conn.closed))
