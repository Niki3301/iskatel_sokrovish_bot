#!/usr/bin/env python3
"""Real 1.0 save → candidate preview, reversible and localhost only."""
import argparse
from contextlib import contextmanager, closing
import json
import os
from pathlib import Path
import selectors
import sqlite3
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


LAUNCH = r"""
from pathlib import Path
import os,sys
# The preview middleware may reset PURR_DB_PATH while importing. Override after import.
mode,db,port = sys.argv[1:]
if mode == 'preview':
    from review_age110 import Preview18Handler as Handler
import server
assert Path(server.__file__).resolve().parent == Path.cwd(), server.__file__
assert not server.storage.URL
server.DB = Path(db)
server.SAVE_KEY = b''
if mode == 'live':
    Handler = server.Handler
with server.ThreadingHTTPServer(('127.0.0.1', int(port)),Handler) as host:
    print('READY', host.server_port, flush=True)
    host.serve_forever()
"""
# Check durable gameplay fields, not every timestamp or UI convenience cache.
SNAPSHOT = """()=>({
 public_id:s.public_id,name:s.name,quest:s.quest,first_night:s.first_night,
 region:s.region,x:s.x,y:s.y,hp:s.hp,xp:s.xp,coins:s.coins,
 mercy:s.mercy,power:s.power,wolf:s.wolf,craft:s.craft,inventory:s.inventory,
 weapon:s.weapon,weapon_upgrade:s.weapon_upgrade,equipped_loot:s.equipped_loot
})"""

@contextmanager
def serve(checkout, mode, db, port=0):
    # No hosted credentials, secrets, application configs or Python overlay.
    env = {k: os.environ[k] for k in ('PATH','HOME','LANG','LC_ALL') if k in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE='1', PURR_DB_PATH=str(db))
    with tempfile.TemporaryFile(mode='w+t') as logs:
        proc = subprocess.Popen([sys.executable,'-B','-c',LAUNCH,mode,str(db),str(port)],
                                cwd=checkout, env=env, stdout=subprocess.PIPE,
                                stderr=logs, text=True)
        try:
            with selectors.DefaultSelector() as signal:
                signal.register(proc.stdout,selectors.EVENT_READ)
                if not signal.select(20):
                    raise RuntimeError(f'{mode} localhost server did not start')
                line = proc.stdout.readline().strip()
            if not line.startswith('READY '):
                raise RuntimeError(f'{mode} localhost server exited before readiness: {line}')
            yield int(line.split()[1])
        except Exception:
            logs.seek(0)
            print('\n'.join(logs.read().splitlines()[-12:]),file=sys.stderr)
            raise
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
            proc.stdout.close()


def load_save(db):
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro', uri=True)) as c:
        return [(token,json.loads(state)) for token,state in c.execute('SELECT token,state FROM players')]


def session_cookie(context, url):
    return next((c for c in context.cookies(url) if c['name']=='purr'),None)


def sandbox(context):
    context.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' else r.abort())


def run(old, candidate, candidate_version=None):
    if old==candidate: raise ValueError('Use distinct baseline and candidate checkouts')
    for checkout in (old,candidate):
        if not (checkout/'server.py').is_file():raise ValueError(f'No game server.py in {checkout}')
    with tempfile.TemporaryDirectory(prefix='purr-compat-') as tmp,sync_playwright() as pw:
        db=Path(tmp)/'cross-version.sqlite3'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None)
        opts=dict(viewport=dict(width=390,height=750),has_touch=True,is_mobile=True,reduced_motion='reduce',service_workers='block')
        context=br.new_context(**opts)
        sandbox(context)
        p=context.new_page()
        p.set_default_timeout(12000)
        errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
        def ready(expr='true'):
            p.wait_for_function('()=>typeof started!==\'undefined\'&&started&&!busy&&('+expr+')',timeout=45000)
        def tap(locator):
            locator.tap()
        def click(label):
            tap(p.get_by_role('button',name=label,exact=True))
        def dimensions():
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            assert p.locator('#world').is_visible()
        try:
            with serve(old,'live',db) as port:
                url=f'http://127.0.0.1:{port}'
                health=p.request.get(url+'/healthz').json()
                assert health['version']=='1.0.0-rc.1' and health['storage']=='sqlite',health
                assert session_cookie(context,url) is None
                p.goto(url)
                ready("s.x===0&&s.y===0&&s.quest==='new'&&!s.weapon")
                dimensions()
                # Just like first_cycle69_test, use visible combat buttons; don't inject a save,
                # call act/navigateTo from the console, synthesize moves, or change SQLite rows.
                tap(p.locator('#combat_block'))
                ready('s.daily.guard')
                p.wait_for_timeout(480)
                tap(p.locator('#combat_strike'))
                tap(p.locator('#combat_spare'))
                ready("s.first_night==='spare'")
                tap(p.locator('#route button').first)
                ready('s.x===2&&s.y===1&&!target')
                click('Помочь Лиске')
                ready("s.quest==='help'")
                tap(p.locator('#route button').first)
                ready('s.x===-3&&s.y===2&&!target')
                for _ in range(3):
                    tap(p.locator('#storyPad .block'))
                    ready('!!s.guard')
                    tap(p.locator('#storyPad .strike'))
                    ready('!s.guard')
                ready("s.wolf===0&&s.hp<100&&s.inventory.includes('Клык')")
                tap(p.locator('#camp'))
                ready('s.x===0&&s.y===0&&!target')
                click('Создать костяной коготь')
                ready("s.weapon==='Костяной коготь'&&s.craft===1&&s.xp>0")
                before=p.evaluate(SNAPSHOT)
                assert p.evaluate("!localStorage.getItem('purr.checkpoint.1')")
                p.reload();ready();assert p.evaluate(SNAPSHOT)==before
                cookie=session_cookie(context,url)
                assert cookie and cookie['httpOnly'] and cookie['sameSite']=='Strict'
                print(f"1.0 RC: helped Liska, defeated wolf, crafted {before['weapon']}, XP {before['xp']}, HP {before['hp']}; saved and reloaded actual gameplay.",flush=True)
            rows=load_save(db)
            assert len(rows)==1 and rows[0][0]==cookie['value']
            assert all(rows[0][1].get(k)==v for k,v in before.items())
            with serve(candidate,'preview',db,port):
                health=p.request.get(url+'/healthz').json()
                assert health['storage']=='sqlite' and health['version']!='1.0.0-rc.1',health
                if candidate_version:assert health['version']==candidate_version,health
                p.goto(url)
                gate=p.get_by_role('button',name='Мне есть 18, войти')
                gate.wait_for()
                assert not p.locator('#world').count()
                assert p.request.post(url+'/state',data={}).status==403
                assert p.request.get(url+'/world').status==403
                assert session_cookie(context,url)==cookie
                assert load_save(db)==rows,(len(load_save(db)),len(rows))
                tap(gate);ready()
                assert session_cookie(context,url)['value']==cookie['value']
                assert p.evaluate(SNAPSHOT)==before
                dimensions()
                p.set_viewport_size(dict(width=690,height=360))
                dimensions()
                assert p.evaluate(SNAPSHOT)==before
                # Save a normal post-migration game action while the phone is rotated.
                tap(p.locator('#camp'))
                ready('s.hp===100')
                after=p.evaluate(SNAPSHOT)
                assert after==dict(before,hp=100)
                p.reload();ready()
                assert p.evaluate(SNAPSHOT)==after
                assert not gate.count()
                dimensions()
                p.set_viewport_size(dict(width=390,height=750))
                dimensions()
                assert p.evaluate(SNAPSHOT)==after
                assert len(load_save(db))==1
                print(f"Candidate {health['version']}: age prompt and both 403s leave old cookie/row intact; same hero, quest, equipment, position and inventory after acceptance. Rest saved and reloaded in landscape; portrait still fits.",flush=True)
                # Independent candidate session cannot inherit or replace the migrated one.
                newcomer=br.new_context(**opts);sandbox(newcomer)
                q=newcomer.new_page();q.on('pageerror',lambda e:errors.append(str(e)))
                q.goto(url);q.get_by_role('button',name='Мне есть 18, войти').tap()
                q.wait_for_function("()=>typeof started!=='undefined'&&started&&s.quest==='new'&&!s.weapon")
                assert q.evaluate('s.public_id')!=before['public_id']
                assert p.evaluate(SNAPSHOT)==after
                assert len(load_save(db))==2
                newcomer.close()
                assert not errors,errors
                print('Independent candidate fresh entry has no migrated gear and a distinct identity. No external traffic or backup restore used.',flush=True)
        finally:br.close()


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('baseline',type=Path,help='Exact 1.0 RC purr source directory')
    args.add_argument('candidate',type=Path,help='Candidate purr source directory')
    args.add_argument('--expect-version',help='Assert the exact healthz release revision')
    a=args.parse_args()
    run(a.baseline.resolve(),a.candidate.resolve(),a.expect_version)
