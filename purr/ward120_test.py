"""Two independent phones choose different wards, restart, and walk different physical routes."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path
from threading import Thread
import json

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'ward.db'
        server.SAVE_KEY=os.urandom(32)
        h=start()
        port=h.server_port
        url='http://127.0.0.1:'+str(port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,844),(844,390))]
        errors=[]
        movement={a:[],b:[]}
        def log(page,req):
            if req.method=='POST' and req.url.endswith('/act'):
                data=req.post_data_json
                if data and data.get('kind')=='move':movement[page].append((data['dx'],data['dy']))
        def choose_arch(p):
            p.locator('#pathsOpen79').tap()
            p.locator('#path79 [data-path79="chapel"]').tap()
        try:
            for p in (a,b):
                p.set_default_timeout(12000)
                p.on('response',lambda res,p=p:log(p,res.request) if res.status==200 else None)
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url,wait_until='domcontentloaded')
                p.wait_for_function('()=>started&&!!s.rain?.ward120&&!busy')
                assert p.evaluate('()=>s.quest==="new"&&!s.rain.ward120.state&&solid("cradle",12,13)')
                choose_arch(p)
            for p,option in ((a,'lit'),(b,'sealed')):
                p.wait_for_function('()=>s.x===9&&s.y===12&&!target&&!busy',timeout=45000)
                assert len(movement[p])==21,movement[p]
                choose_arch(p)
                p.locator('#arch110 [data-ward-choice="'+option+'"]').tap()
                p.locator('#archWard120[data-state="'+option+'"]').wait_for()
                assert p.locator('[data-arch-route="west"]').is_visible()
                assert p.locator('[data-arch-route="north"]').is_visible()
                assert p.locator('[data-ward-choice]').count()==0
                assert p.evaluate('()=>s.quest==="new"&&s.coins===0&&s.inventory.length===0')
                p.screenshot(path='/tmp/purr-ward120-'+option+'.png')
            assert a.evaluate('()=>!solid("cradle",12,13)')
            assert b.evaluate('()=>solid("cradle",12,13)')
            h.shutdown();h.server_close()
            with server.db() as db:
                records=[json.loads(row[0]) for row in db.execute('SELECT state FROM players')]
                assert len(records)==2 and {row['rain76']['chapel'] for row in records}=={'lit','sealed'}
            # Reopen the same database and HTTP origin with a new server instance.
            h=server.ThreadingHTTPServer(('127.0.0.1',port),server.Handler)
            Thread(target=h.serve_forever,daemon=True).start()
            for p,option in ((a,'lit'),(b,'sealed')):
                p.reload(wait_until='domcontentloaded')
                p.wait_for_function("option=>started&&!busy&&s.x===9&&s.y===12&&s.rain.ward120.state===option",arg=option)
                choose_arch(p)
                p.locator('#archWard120[data-state="'+option+'"]').wait_for()
                movement[p].clear()
            a.locator('#arch110 [data-ward-route="roof"]').tap()
            b.locator('#arch110 [data-arch-route="west"]').tap()
            a.wait_for_function('()=>s.x===15&&s.y===13&&!target&&!busy',timeout=23000)
            b.wait_for_function('()=>s.x===12&&s.y===14&&!target&&!busy',timeout=23000)
            assert len(movement[a])==7 and len(movement[b])==5,movement
            assert a.evaluate('()=>s.rain.entries.includes("Боковой проход часовни")&&!s.rain.entries.includes("Старая арка")&&!solid("cradle",12,13)')
            assert b.evaluate('()=>s.rain.entries.includes("Старая арка")&&!s.rain.entries.includes("Боковой проход часовни")&&solid("cradle",12,13)')
            assert not errors,errors
            for p,option in ((a,'lit'),(b,'sealed')):
                p.set_viewport_size(dict(width=844,height=390))
                p.wait_for_function('()=>c.clientWidth>c.clientHeight')
                p.screenshot(path='/tmp/purr-ward120-gate-'+option+'.png')
            print('Два мобильных профиля: оба дошли пешком, разные решения сохранились после перезапуска HTTP и повторного входа. Лампада — 7 шагов к крышам через новую калитку; печать — 5 шагов к Старой арке. Без наград и без сюжетного допуска.')
        finally:
            br.close();h.shutdown();h.server_close()

if __name__=='__main__':run()
