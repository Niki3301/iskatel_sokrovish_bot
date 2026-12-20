"""Fresh mobile profiles reach story, hunting, caravan and ranked queue without a forced tutorial."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'opening100.db'
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320))]
        errors=[]
        try:
            def boot(p):
                p.wait_for_function('()=>started&&!!s.rain&&!busy')
            def open_paths(p):
                p.locator('#pathsOpen79').tap()
                path=p.locator('#path79')
                path.wait_for()
                assert path.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                return path
            def pick(p,key):
                open_paths(p).locator('[data-path79="'+key+'"]').tap()
            for p in (a,b):
                p.set_default_timeout(12000)
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url);boot(p)
                assert p.locator('dialog[open]').count()==0
                assert p.evaluate('()=>s.quest==="new"&&s.x===0&&s.y===0')
                assert p.locator('#pathsOpen79').is_visible()
                assert p.locator('#pathsOpen79 small').inner_text()=='Сюжет · Охота · Караван · Арена 1×1'
            pick(a,'hunt')
            a.locator('#huntBook').wait_for()
            assert a.evaluate('()=>s.quest==="new"&&!s.hunts.run&&s.x===0&&s.y===0')
            a.locator('#huntClose').tap()
            pick(a,'story')
            a.wait_for_function('()=>s.x===2&&s.y===1&&!target&&s.quest==="new"')
            pick(b,'duel')
            b.locator('#arena73').wait_for()
            b.wait_for_function('()=>!!arena73')
            assert b.evaluate('()=>!arena73.ranking.ticket&&s.quest==="new"&&s.x===0&&s.y===0')
            b.locator('#arena73').get_by_role('button',name='Встать в очередь',exact=True).tap()
            b.wait_for_function('()=>!!arena73.ranking.ticket&&s.quest==="new"')
            pick(a,'caravan')
            a.wait_for_function('()=>s.x===18&&s.y===18&&!target&&s.quest==="new"&&s.rain.lantern94?.board',timeout=45000)
            a.set_viewport_size(dict(width=568,height=320))
            pick(a,'caravan')
            a.locator('#rain76').get_by_role('heading',name='Квартал Медных фонарей').wait_for()
            assert a.evaluate('()=>s.quest==="new"&&!s.lantern94.route')
            assert not errors,errors
            print('Два новых профиля: не было автооткрытия, стартовый сюжет, журнал охоты без старта, рейтинговая очередь без квеста, реальный проход к каравану, после поворота — условия квартала.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
