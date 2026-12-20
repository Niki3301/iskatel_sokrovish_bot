"""Fresh mobile profiles can take all six kits through their signature turns."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'kits.db'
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
            team()
            assert d.locator('.dojoKits85 section').count()==6
            paths=d.locator('.dojoKits85 .dojoWeaponShape85').evaluate_all("(xs)=>xs.map(x=>x.getAttribute('d'))")
            assert len(set(paths))==6
            for kit,name,actions,damage,harm in (
                ('claws','Рваный коготь',['← Шаг','Шаг →','Рваная серия'],11,0),
                ('chaser','Гонец',['Перескок'],5,0),
                ('hammer','Кузнец',['← Шаг','Поднять молот','Обрушить молот'],15,0),
                ('sentinel','Дозорный',['Встречный блок'],0,0),
                ('chain','Канатчик',['← Шаг','Блок','Зацеп'],0,0),
                ('phantom','Призрак',['Подмена','Вернуться к двойнику'],0,10),
            ):
                d.get_by_role('button',name='Тренироваться: '+name,exact=True).tap()
                page.wait_for_function('kit=>s.dojo?.run?.kit===kit&&!dojoBusy71',arg=kit)
                for n,label in enumerate(actions,1):
                    step(label,n)
                    if label=='Поднять молот':
                        page.set_viewport_size(dict(width=568,height=320))
                        assert d.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().bottom<=innerHeight')
                        assert d.get_by_text('Молот поднят.',exact=False).first.is_visible()
                        page.reload()
                        page.wait_for_function("()=>started&&s.dojo?.run?.prepared==='hammer'")
                        team()
                    if label=='Подмена':
                        assert d.get_by_label('Клетка 2, ложный след').is_visible()
                assert page.evaluate('()=>s.dojo.run.fx.damage')==damage
                assert page.evaluate('()=>s.dojo.run.fx.harm')==harm
                print(f'{kit}: {actions[-1]} resolves in mobile UI')
                d.get_by_role('button',name='Закончить тренировку',exact=True).tap()
                page.wait_for_function('()=>s.dojo?.run===null&&!dojoBusy71')
            assert not errors,errors
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
