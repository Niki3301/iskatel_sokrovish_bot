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
    'CREATE TABLE IF NOT EXISTS watches (zone TEXT PRIMARY KEY,period BIGINT NOT NULL,score INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS receipts (id TEXT PRIMARY KEY,actor TEXT NOT NULL,product TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS caravan (day INTEGER,actor TEXT,zone TEXT,claimed INTEGER,PRIMARY KEY(day,actor))',
    'CREATE INDEX IF NOT EXISTS caravan_region ON caravan(day,zone)',
    'CREATE TABLE IF NOT EXISTS swaps (first_id TEXT PRIMARY KEY,second_id TEXT UNIQUE NOT NULL,details TEXT NOT NULL,expires BIGINT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS item_types (slot TEXT, ordinal INTEGER,name TEXT NOT NULL, PRIMARY KEY(slot,ordinal))',
    'CREATE TABLE IF NOT EXISTS history (id TEXT PRIMARY KEY, actor TEXT NOT NULL, details TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS region_supply (zone TEXT PRIMARY KEY, balance INTEGER NOT NULL)',
    'CREATE TABLE IF NOT EXISTS standings (id TEXT PRIMARY KEY, name TEXT NOT NULL, rating INTEGER NOT NULL)',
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
                    for sql in schema:Postgres(conn).execute(sql)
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
            if conn.execute("PRAGMA user_version").fetchone()[0]<4:
                with init_lock,conn:
                    conn.execute('BEGIN IMMEDIATE')
                    for sql in schema:conn.execute(sql)
                    seed(conn)
                    conn.execute("PRAGMA user_version=4")
            yield conn
        return
    with slots:
        current=postgres_pool()
        conn=current.getconn()
        try:
            with conn:yield Postgres(conn)
        finally:
            current.putconn(conn,close=bool(conn.closed))
