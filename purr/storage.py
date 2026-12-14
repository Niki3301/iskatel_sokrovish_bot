"""SQLite in development, PostgreSQL when DATABASE_URL is configured."""
from contextlib import contextmanager, closing
from threading import Lock, BoundedSemaphore
import os, sqlite3

URL=os.getenv('DATABASE_URL')
schema=(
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
                    for sql in schema:Postgres(conn).execute(sql)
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
            for sql in schema:conn.execute(sql)
            yield conn
        return
    with slots:
        current=postgres_pool()
        conn=current.getconn()
        try:
            with conn:yield Postgres(conn)
        finally:
            current.putconn(conn,close=bool(conn.closed))
