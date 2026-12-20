"""Two real browsers plus a solo player: route, retry, restart and evacuation."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'hunt.db'
        with server.db() as c:
            c.execute("INSERT INTO fellowships VALUES ('lab-party',NULL,0,'[]')")
            for i,name in enumerate(('Мох','Дым','Тень')):
                state=server.migrate(dict(server.fresh(),region='cradle',x=49,y=9,name=name))
                actor=f'hunt-{i}'
                c.execute('INSERT INTO players VALUES (?,?)',(actor,json.dumps(state)))
                if i<2:c.execute('INSERT INTO fellowship_members VALUES (?,?,?)',(actor,'lab-party',i))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,d=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
                 for w,h in ((390,750),(568,320),(390,750))]
        errors=[]
        try:
            def boot(p):
                p.goto(url)
                p.wait_for_function('()=>started&&!!exp77')
            def modal(p):
                p.locator('#expOpen77').tap()
                p.locator('#exp77').wait_for()
            def tap(p,label):
                p.locator('#exp77').get_by_role('button',name=label,exact=True).tap()
            def wait(p,cond,ms=20000):
                p.wait_for_function('()=>started&&!!exp77&&!busy&&!expBusy77&&('+cond+')',timeout=ms)
            def go(p,stage,job=None):
                wait(p,f'exp77.run?.phase==="route"&&exp77.run.stage==={stage}'+
                     (f'&&exp77.run.allowed.includes("{job}")' if job else ''))
                if not p.evaluate('()=>closeTo(...exp77.run.point)'):
                    tap(p,'К отметке')
                    wait(p,'!target&&!walk&&closeTo(...exp77.run.point)',ms=40000)
                    modal(p)
            for i,p in enumerate((a,b,d)):
                p.set_default_timeout(12000)
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.context.add_cookies([dict(name='purr',value=f'hunt-{i}',url=url)])
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
            tap(a,'Охотиться отрядом')
            tap(a,'Разведчик');tap(b,'Механик')
            for n in (0,1):
                go(a,n,'track');tap(a,'Пустить Пушка по следу')
            def signal(p):
                go(p,2,'signal');tap(p,'Подать сигнал')
            def hook(p,side):
                go(p,2,'valve');tap(p,side)
            def defense(p,move):
                go(p,2,'guard');tap(p,move)
            signal(a);hook(b,'Крюк слева')
            wait(a,'exp77.run?.ready.includes("mechanic")')
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            a.reload();wait(a,'exp77.run?.round===0&&exp77.run.ready.includes("mechanic")')
            a.set_viewport_size(dict(width=568,height=320));modal(a)
            defense(a,'Блок') # intentionally wrong
            wait(a,'exp77.run.round===0&&exp77.run.pressure===1')
            for side,move in (('Крюк слева','Уворот'),('Крюк справа','Блок'),('Крюк справа','Уворот')):
                signal(a);hook(b,side);defense(a,move)
            go(b,3,'rescue');tap(b,'Вывести раненого')
            for p in (a,b):
                wait(p,'exp77.run?.phase==="done"');tap(p,'Забрать награду')
                wait(p,'exp77.run.mine_claimed&&s.rain_exp77_awards.includes("hunt86")')
                assert p.locator('#exp77').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            print('Два мобильных профиля: разные станции, перезапуск, ошибочный блок, спасение, обе награды.',flush=True)
            wait(d,'exp77.run===null');tap(d,'Охотиться одному')
            for n in (0,1):
                go(d,n,'track');tap(d,'Пустить Пушка по следу')
            for side,move in (('Крюк слева','Уворот'),('Крюк справа','Блок'),('Крюк справа','Уворот')):
                signal(d);hook(d,side);defense(d,move)
            go(d,3,'rescue');tap(d,'Вывести раненого')
            wait(d,'exp77.run.phase==="done"');tap(d,'Забрать награду')
            wait(d,'exp77.run.mine_claimed&&s.rain_exp77_awards.includes("hunt86")')
            assert not errors,errors
            print('Соло: весь маршрут проходим без отряда, награда получена.',flush=True)
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
