"""Authenticated watcher gets only delayed frames and loses access on revoke."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'watch.db'
        with server.db() as c:
            for tok,name in [('a','Мох'),('b','Дым'),('c','Искра')]:
                state=server.migrate(dict(server.fresh(),region='cradle',x=0,y=0,name=name))
                c.execute('INSERT INTO players VALUES (?,?)',(tok,json.dumps(state)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,v=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(390,750),(568,320))]
        errors=[]
        try:
            def boot(p,k):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url);p.wait_for_function('()=>started')
                p.locator('[data-tab=team]').tap()
            def arena(p):p.locator('#arenaOpen73').tap()
            def tap(p,label):
                p.wait_for_function('()=>!busy&&!arenaBusy73&&!paused')
                p.locator('#arena73').get_by_role('button',name=label,exact=True).click()
            def wait(p,cond):
                p.wait_for_function('()=>!!arena73&&!arenaBusy73&&('+cond+')',timeout=20000)
            for p,k in ((a,'a'),(b,'b'),(v,'c')):boot(p,k)
            for p in (a,b):arena(p)
            tap(a,'Вызвать: Дым')
            tap(b,'Принять вызов')
            for p in (a,b):
                wait(p,"arena73.match?.phase==='choose'")
                p.locator('#arena73').get_by_text('Зрители по коду',exact=True).click()
            tap(a,'Разрешить зрителей')
            wait(a,'arena73.match.watch.mine&&!arena73.match.watch.code')
            tap(b,'Разрешить зрителей')
            wait(a,'!!arena73.match.watch.code')
            code=a.evaluate('()=>arena73.match.watch.code')
            v.locator('#watchOpen89').tap()
            v.locator('#watch89').get_by_label('Код просмотра').fill(code)
            v.locator('#watch89').get_by_role('button',name='Смотреть бой').tap()
            v.locator('#watch89').get_by_text('Ждём первый разыгранный ход и задержку.').wait_for()
            tap(a,'Хищник');tap(b,'Страж')
            for p in (a,b):wait(p,"arena73.match?.phase==='battle'")
            tap(a,'Рывок')
            wait(a,'arena73.match?.my_pick==="pounce"')
            assert v.evaluate('()=>watch89Latest.tape.length===0')
            tap(b,'Блок')
            wait(a,'arena73.match?.turn===1')
            raw=v.evaluate("code=>request('/arena-watch',{headers:{'X-Purr-Watch':code}}).then(r=>r.json())",code)
            assert raw['tape']==[] and 'turn' not in raw and 'picks' not in raw
            v.get_by_text('Показан ход 1',exact=True).wait_for(timeout=28000)
            assert v.locator('#watch89').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            tap(a,'Отозвать просмотр')
            v.get_by_text('Показ закрыт или код больше не действует.').wait_for(timeout=12000)
            assert v.evaluate('()=>watch89Latest===null')
            assert not errors,errors
            print('Два бойца и зритель: отдельное согласие, ни одного раннего хода, задержка, отзыв доступа.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
