"""Fresh touch user: no quest gate, all styles, screen rotation, resuming an isolated match."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path
from test_dojo71 import SOLUTIONS
import dojo


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'dojo.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.set_default_timeout(12000)
        url=f'http://127.0.0.1:{http.server_port}'
        d=page.locator('#dojo71')
        def team():
            page.locator('[data-tab=team]').tap()
            page.locator('#dojoOpen71').tap()
        try:
            page.goto(url)
            page.wait_for_function("()=>started&&s.quest==='new'")
            team()
            before=page.evaluate("()=>[s.xp,s.coins,s.rating,s.wins,s.losses,s.quest,s.loot.length,s.x,s.y]")
            for style,seq in SOLUTIONS.items():
                d.get_by_role('button',name='Тренироваться: '+dojo.STYLES[style]['name'],exact=True).tap()
                page.wait_for_function('key=>s.dojo?.run?.style===key&&!dojoBusy71',arg=style)
                assert d.locator('.dojoCell71.danger71').count()==1
                for rev,key in enumerate(seq.split(),1):
                    label=next(m[1] for m in dojo.BASIC+dojo.SPECIAL[style] if m[0]==key)
                    d.get_by_role('button',name=label,exact=True).tap()
                    page.wait_for_function('rev=>s.dojo?.run?.rev===rev&&!dojoBusy71',arg=rev)
                    if rev==1 and style=='predator':
                        runid=page.evaluate('()=>s.dojo.run.id')
                        page.set_viewport_size(dict(width=568,height=320))
                        assert d.is_visible()
                        assert d.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().bottom<=innerHeight')
                        retry=page.request.post(url+'/act',data=dict(kind='dojo_turn',run=runid,rev=0,action='brace'))
                        assert retry.status==400,retry.text()
                        page.reload()
                        page.wait_for_function("id=>started&&s.dojo?.run?.id===id&&s.dojo.run.rev===1",arg=runid)
                        team()
                    if rev==1 and style=='echo':page.set_viewport_size(dict(width=320,height=540))
                d.get_by_text('Тренировка выиграна',exact=True).wait_for()
            assert before==page.evaluate("()=>[s.xp,s.coins,s.rating,s.wins,s.losses,s.quest,s.loot.length,s.x,s.y]")
            assert not errors,errors
            print('Three touch victories; nine style moves; no XP, rating or quest changes; rotated, reloaded and rejected stale turn.')
        finally:br.close();http.shutdown();http.server_close()


if __name__=='__main__':run()
