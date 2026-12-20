"""Fresh touch profiles play the two openings without quests, then switch paths."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'opening.db'
        legacy=server.migrate(dict(server.fresh(),x=3,y=2,coins=48,xp=35,quest='help',name='Старый кот'))
        for key in ('rain76','rain78','rain_exp77_awards','dojo71'):
            legacy.pop(key,None)
        with server.db() as c:
            c.execute('INSERT INTO players VALUES (?,?)',('old-route',json.dumps(legacy)))
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,old=[br.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,reduced_motion='reduce')
                 for w,h,touch in ((390,750,True),(568,320,True),(1280,780,False))]
        errors=[]
        try:
            def boot(p):
                p.wait_for_function('()=>started&&!!s.rain&&!busy')
            def paths(p):
                p.locator('#pathsOpen79').tap()
                p.locator('#path79').wait_for()
                assert p.locator('#path79').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            def select(p,key):
                p.locator('#path79 [data-path79="'+key+'"]').tap()
            old.context.add_cookies([dict(name='purr',value='old-route',url=url)])
            for p in (a,b,old):
                p.set_default_timeout(12000)
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url);boot(p)
            assert old.evaluate('()=>s.quest==="help"&&s.x===3&&s.y===2&&s.coins===48&&s.xp===35&&s.rain.won.length===0')
            paths(a);select(a,'west')
            paths(b);select(b,'train')
            b.locator('#dojo71').wait_for()
            b.locator('#dojo71').get_by_role('button',name='Закрыть',exact=True).tap()
            paths(b);select(b,'duel')
            b.wait_for_function('()=>!!arena73')
            assert b.evaluate('()=>s.quest==="new"&&s.x===0&&s.y===0&&!arena73.ranking.ticket')
            b.locator('#arena73').get_by_role('button',name='Встать в очередь',exact=True).tap()
            b.wait_for_function('()=>!!arena73.ranking.ticket&&!arena73.match')
            a.wait_for_function('()=>s.x===12&&s.y===14&&!target&&s.quest==="new"',timeout=45000)
            a.locator('#rainOpen76').tap()
            assert a.locator('#rain76').get_by_text('Крыши дозора',exact=True).count()>0
            a.locator('#rain76').get_by_role('button',name='Закрыть',exact=True).tap()
            a.locator('#openPrefs').tap()
            a.locator('#stickMode').select_option('on')
            a.locator('#stickSize79').select_option('large')
            a.locator('#fightSize79').select_option('large')
            a.reload();boot(a)
            a.set_viewport_size(dict(width=568,height=320))
            assert a.evaluate('()=>document.body.dataset.stickSize==="large"&&document.body.dataset.fightSize==="large"')
            assert a.locator('#stick').bounding_box()['width']>=70
            paths(a);select(a,'duel')
            a.wait_for_function('()=>!!arena73')
            a.locator('#arena73').get_by_role('button',name='Встать в очередь',exact=True).tap()
            for p,k in ((a,'Хищник'),(b,'Эхо')):
                p.wait_for_function('()=>arena73.match?.phase==="choose"')
                p.locator('#arena73').get_by_role('button',name=k,exact=True).tap()
            for p in (a,b):
                p.wait_for_function('()=>arena73.match?.phase==="battle"')
                assert p.evaluate('()=>arena73.match.hp.every(n=>n===36)&&s.quest==="new"&&s.xp===0')
            assert a.locator('#arena73 button:visible').first.bounding_box()['height']>=50
            a.reload();boot(a)
            paths(a);select(a,'duel')
            a.wait_for_function('()=>arena73?.match?.phase==="battle"')
            assert not errors,errors
            print('Два входа без квеста, реальный проход ногами, тренировочная и живая арена, настройки после поворота, старая запись и восстановление матча.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
