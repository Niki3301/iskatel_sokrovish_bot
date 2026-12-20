"""Two independent phone sessions, a real process restart and one disposable world."""
import http.client
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
import server
import storage


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        db=Path(temp)/'world.db'
        env={**os.environ,'PURR_DB_PATH':str(db),'PURR_SAVE_KEY':''}
        with socket.socket() as chosen:
            chosen.bind(('127.0.0.1',0))
            port=chosen.getsockname()[1]
        url=f'http://127.0.0.1:{port}'
        with storage.database(db) as c:
            for token,x,y in [('carrier',25,22),('watcher',44,22)]:
                s=server.migrate(dict(server.fresh(),x=x,y=y))
                s.pop('dam82')
                if token=='carrier':s['depot81']=dict(found=True,cargo='delivered')
                c.execute('INSERT INTO players VALUES (?,?)',(token,json.dumps(s)))
        def start():
            cmd=f'import server; server.ThreadingHTTPServer(("127.0.0.1",{port}),server.Handler).serve_forever()'
            proc=subprocess.Popen([sys.executable,'-c',cmd],env=env)
            try:
                stop=time.monotonic()+10
                while time.monotonic()<stop:
                    c=http.client.HTTPConnection('127.0.0.1',port,timeout=1)
                    try:
                        c.request('GET','/healthz')
                        res=c.getresponse()
                        if res.status==200:
                            assert json.loads(res.read())['storage']=='sqlite'
                            return proc
                    except OSError:
                        time.sleep(.1)
                    finally:c.close()
                raise AssertionError('Test server did not start')
            except BaseException:
                proc.terminate();proc.wait()
                raise
        srv=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        errors=[]
        def wait(page,condition):
            page.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+condition+')',timeout=45000)
        def player(token,wide):
            page=br.new_page(viewport=dict(width=690,height=360) if wide else dict(width=390,height=760),
                             is_mobile=True,has_touch=True,reduced_motion='reduce')
            page.context.add_cookies([dict(name='purr',value=token,url=url)])
            page.add_init_script("localStorage.setItem('purr.quality','low')")
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.set_default_timeout(12000)
            page.goto(url);wait(page,'!!s.rain.dam82')
            return page
        def city(page):
            if not page.locator('#rain76').is_visible():page.locator('#rainOpen76').tap()
        def tap(page,label):
            page.locator('#rain76').get_by_role('button',name=label,exact=True).tap()
        def walk(page,label,x,y):
            city(page);tap(page,label)
            wait(page,f's.x==={x}&&s.y==={y}&&!target')
        def text(page,phrase):
            return page.locator('#rain76').get_by_text(phrase,exact=True)
        try:
            a,b=player('carrier',False),player('watcher',True)
            assert a.evaluate('s.public_id')!=b.evaluate('s.public_id')
            city(b)
            assert text(b,'Вода высокая. Нижний брод затоплен, верхний мост открыт.').is_visible()
            assert b.evaluate("solid('cradle',46,22)&&!solid('cradle',46,18)")
            walk(b,'Верхний мост',46,18)
            walk(b,'Караванный пост',43,21)
            city(b)
            city(a);tap(a,'Взять запчасти для плотины')
            wait(a,'s.rain.dam82.stage==="loaded"')
            walk(a,'Караванный пост',43,21)
            city(a);tap(a,'Отметить груз на посту')
            wait(a,'s.rain.dam82.stage==="checked"')
            walk(a,'Мастер у плотины',44,23)
            city(a);tap(a,'Передать запчасти мастеру')
            wait(a,'s.rain.dam82.stage==="done"&&s.coins===20&&s.xp===24')
            b.bring_to_front()
            wait(b,'s.rain.dam82.revision===1&&s.rain.dam82.stage==="none"&&s.xp===0')
            assert text(b,'Вода спала. Нижний брод открыт для всех.').is_visible()
            assert b.evaluate("!solid('cradle',46,22)&&!solid('cradle',46,18)")
            walk(b,'Нижний брод',46,22)
            srv.terminate();srv.wait(timeout=10)
            srv=start()
            b.reload();wait(b,'s.x===46&&s.y===22&&s.rain.dam82.water==="low"')
            city(b)
            assert b.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            walk(b,'Дальний берег',49,22)
            a.reload();wait(a,'s.rain.dam82.stage==="done"&&s.coins===20&&s.xp===24')
            assert not errors,errors
            print('Два мобильных профиля: мост при высокой воде, сдача груза, общий брод без перезагрузки, сохранение брода и награды после перезапуска процесса.')
        finally:
            br.close();srv.terminate();srv.wait(timeout=10)


if __name__=='__main__':run()
