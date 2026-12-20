"""Arena poses, telegraphs and non-color feedback in ordinary and low-quality rendering."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'visual.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True)
        page.set_default_timeout(12000)
        d=page.locator('#dojo71')
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        url=f'http://127.0.0.1:{http.server_port}'
        def team():
            page.locator('[data-tab=team]').tap()
            page.locator('#dojoOpen71').tap()
        def step(label,n):
            d.get_by_role('button',name=label,exact=True).tap()
            page.wait_for_function('n=>s.dojo?.run?.rev===n&&!dojoBusy71',arg=n)
        try:
            page.goto(url)
            page.wait_for_function('()=>started')
            page.locator('#sound').tap()
            page.wait_for_function("()=>audio?.state==='running'&&soundOn")
            page.evaluate("""()=>{window.cues=[];const t=tone,n=noise;
                tone=(...a)=>{cues.push(['tone',a[0],a[1]]);t(...a)};
                noise=(...a)=>{cues.push(['noise',a[2]]);n(...a)};
            }""")
            team()
            shapes=[d.locator('.dojoStyles71:not(.dojoKits85) svg[data-figure='+style+'] path.body').get_attribute('d') for style in ('predator','guard','echo')]
            assert len(set(shapes))==3
            patterns=set()
            samples=[]
            for style,label,move,anim in (
                ('predator','Хищник','Рывок','dojoRake72'),
                ('guard','Страж','Перехват','dojoGuard72'),
                ('echo','Эхо','Ложный след','dojoEcho72')):
                d.get_by_role('button',name='Тренироваться: '+label,exact=True).tap()
                page.wait_for_function('style=>s.dojo?.run?.style===style&&!dojoBusy71',arg=style)
                lunge=d.locator('[data-cue=lunge]')
                assert lunge.count()==1
                patterns.add(lunge.locator('path').get_attribute('d'))
                page.evaluate('()=>{cues.length=0}')
                step(move,1)
                figure=d.locator('.active71 svg[data-figure='+style+']')
                assert figure.evaluate('(e)=>getComputedStyle(e).animationName')==anim
                samples.append(page.evaluate('()=>cues.slice()'))
                sweep=d.locator('[data-cue=sweep]')
                assert sweep.count()>=2
                patterns.add(sweep.first.locator('path').get_attribute('d'))
                if style=='echo':
                    assert d.locator('.dojoAfter72').is_visible()
                    page.set_viewport_size(dict(width=568,height=320))
                    assert d.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().bottom<=innerHeight')
                    page.evaluate("()=>{localStorage.setItem('purr.quality','low')}")
                    page.emulate_media(reduced_motion='reduce')
                    page.reload()
                    page.wait_for_function("()=>started&&quality==='low'&&reduced&&s.dojo.run.rev===1")
                    team()
                    step('Блок',2)
                    assert d.locator('[data-cue=open]').count()==1
                    patterns.add(d.locator('[data-cue=open] path').get_attribute('d'))
                    assert d.locator('.active71 .dojoFigure72').evaluate('(e)=>getComputedStyle(e).animationName')=='none'
                    assert d.locator('.dojoBoard71').get_attribute('data-pattern')=='open'
                    assert d.get_by_text('Наставник открыт',exact=True).is_visible()
                d.get_by_role('button',name='Закончить тренировку',exact=True).tap()
                page.wait_for_function('()=>s.dojo?.run===null&&!dojoBusy71')
            assert len(patterns)==3
            assert all(samples) and len({str(x) for x in samples})==3,samples
            assert not errors,errors
            print('Different SVG silhouettes and forecasts, motion/sound per style, low-quality landscape without animation still exposes open window.')
        finally:br.close();http.shutdown();http.server_close()


if __name__=='__main__':run()
