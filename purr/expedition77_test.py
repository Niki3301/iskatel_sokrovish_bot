"""Real mobile clients: three roles, restart between commitments, hard and solo routes."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'expedition.db'
        with server.db() as c:
            c.execute("INSERT INTO fellowships VALUES ('lab-party',NULL,0,'[]')")
            for i,name in enumerate(('Мох','Дым','Тень','Искра')):
                state=server.migrate(dict(server.fresh(),region='cradle',x=24,y=22,name=name))
                actor=f'lab-{i}'
                c.execute('INSERT INTO players VALUES (?,?)',(actor,json.dumps(state)))
                if i<3:c.execute('INSERT INTO fellowship_members VALUES (?,?,?)',(actor,'lab-party',i))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,c,d=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
                 for w,h in ((390,750),(568,320),(390,750),(390,750))]
        errors=[]
        try:
            def boot(p):
                p.goto(url)
                p.wait_for_function('()=>started&&!!exp77')
            def start_modal(p):
                p.locator('#expOpen77').tap()
                p.locator('#exp77').wait_for()
            def tap(p,label):
                p.locator('#exp77').get_by_role('button',name=label,exact=True).tap()
            def wait(p,cond,ms=20000):
                p.wait_for_function('()=>started&&!!exp77&&!busy&&!expBusy77&&('+cond+')',timeout=ms)
            def go(p,stage):
                wait(p,f'exp77.run?.phase==="route"&&exp77.run.stage==={stage}')
                if not p.evaluate('()=>closeTo(...exp77.run.point)'):
                    tap(p,'К отметке')
                    wait(p,'!target&&!walk&&closeTo(...exp77.run.point)',ms=40000)
                    start_modal(p)
            for i,p in enumerate((a,b,c,d)):
                p.set_default_timeout(12000)
                if i in (0,2,3):p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.context.add_cookies([dict(name='purr',value=f'lab-{i}',url=url)])
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);start_modal(p)
            tap(a,'Начать штормовой маршрут')
            for p,k,label in ((a,'scout','Разведчик'),(b,'mechanic','Механик'),(c,'guard','Страж')):
                tap(p,label)
                wait(p,f'exp77.run?.members[exp77.run.you]?.role==="{k}"')
            print('roles',flush=True)
            assert d.evaluate('()=>exp77.run===null')
            go(a,0);tap(a,'Прочитать отметку')
            go(c,1);tap(c,'Правый клапан')
            go(b,2);tap(b,'Левый клапан')
            for p in (a,b,c):go(p,3)
            print('hard route',flush=True)
            tap(a,'Подать сигнал');tap(b,'Правый клапан')
            wait(c,'exp77.run?.ready?.includes("mechanic")')
            b.context.set_offline(True)
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            wait(c,'exp77.run?.round===0&&exp77.run.ready.includes("mechanic")&&!exp77.run.members[1].online')
            b.context.set_offline(False)
            b.reload();wait(b,'started&&exp77.run?.round===0&&exp77.run.ready.includes("mechanic")')
            start_modal(b)
            print('resumed',flush=True)
            tap(c,'Уворот')
            for valve,guard in [('Правый клапан','Блок'),('Левый клапан','Уворот')]:
                tap(a,'Подать сигнал');tap(b,valve);tap(c,guard)
            for p in (a,b,c):
                wait(p,'exp77.run?.phase==="done"')
                tap(p,'Забрать награду')
                wait(p,'s.xp>=32&&exp77.run.mine_claimed')
                assert p.evaluate("()=>s.rain_exp77_awards.join(',')==='hard'&&s.rating===1000")
            assert b.locator('#exp77').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')

            print('team claimed',flush=True)
            tap(d,'Идти одному')
            go(d,0);tap(d,'Прочитать отметку')
            go(d,1);tap(d,'Правый клапан')
            go(d,2)
            for valve,guard in [('Правый клапан','Блок'),('Левый клапан','Уворот')]:
                tap(d,'Подать сигнал');tap(d,valve);tap(d,guard)
            tap(d,'Забрать награду')
            wait(d,'exp77.run?.phase==="done"&&exp77.run.mine_claimed')
            assert d.evaluate("()=>s.rain_exp77_awards.join(',')==='solo'")
            assert not errors,errors
            print('Три независимых игрока: роли, другой штормовой путь, серверный перезапуск после выбора клапана, все получили награду; отдельный соло-проход.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
