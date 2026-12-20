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
    'CREATE TABLE IF NOT EXISTS arena_rank_games (id TEXT PRIMARY KEY,first_id TEXT NOT NULL,second_id TEXT NOT NULL,day INTEGER NOT NULL,ended DOUBLE PRECISION NOT NULL,map TEXT NOT NULL,reason TEXT NOT NULL,counted INTEGER NOT NULL,note TEXT NOT NULL,turns INTEGER NOT NULL)',
    'CREATE INDEX IF NOT EXISTS arena_rank_pairs ON arena_rank_games(first_id,second_id,day,counted)',
    'CREATE TABLE IF NOT EXISTS arena_rank_log (match_id TEXT,actor TEXT,opponent TEXT NOT NULL,outcome TEXT NOT NULL,delta INTEGER NOT NULL,score INTEGER NOT NULL,advice TEXT NOT NULL,PRIMARY KEY(match_id,actor))',
    'CREATE INDEX IF NOT EXISTS arena_rank_history ON arena_rank_log(actor,match_id)',
    'CREATE TABLE IF NOT EXISTS rain_expeditions (id TEXT PRIMARY KEY,details TEXT NOT NULL,expires DOUBLE PRECISION NOT NULL)',
    'CREATE INDEX IF NOT EXISTS rain_exp_expiry ON rain_expeditions(expires)',
    'CREATE TABLE IF NOT EXISTS rain_expedition_members (actor TEXT PRIMARY KEY,run_id TEXT NOT NULL,seat INTEGER NOT NULL,UNIQUE(run_id,seat))',
    'CREATE TABLE IF NOT EXISTS players (token TEXT PRIMARY KEY,state TEXT NOT NULL)',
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
            if conn.execute("PRAGMA user_version").fetchone()[0]<9:
                with init_lock,conn:
                    conn.execute('BEGIN IMMEDIATE')
                    for sql in schema:conn.execute(sql)
                    seed(conn)
                    conn.execute("PRAGMA user_version=9")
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
