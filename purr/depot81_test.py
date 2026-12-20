"""Explore both approaches and bring the cargo home, no story flags."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'depot.db'
        me=server.migrate(dict(server.fresh(),x=24,y=22))
        with server.db() as c:c.execute('INSERT INTO players VALUES (?,?)',('depot-lab',json.dumps(me)))
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        pg=br.new_page(viewport=dict(width=390,height=750),is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        try:
            pg.set_default_timeout(12000)
            pg.context.add_cookies([dict(name='purr',value='depot-lab',url=url)])
            pg.add_init_script("localStorage.setItem('purr.quality','low')")
            pg.on('pageerror',lambda e: errors.append(str(e)))
            pages=[]
            pg.on('framenavigated',lambda f: pages.append(f.url))
            def wait(cond):
                pg.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+cond+')',timeout=45000)
            def city():
                pg.locator('#rainOpen76').tap();pg.locator('#rain76').wait_for()
            def tap(label):
                pg.locator('#rain76').get_by_role('button',name=label,exact=True).tap()
            pg.goto(url);wait('!!s.rain');city()
            tap('Восточные ворота · Депо')
            wait('s.x===28&&s.y===20&&s.rain.depot81.found&&!target&&s.quest==="new"')
            city();tap('Сигнальный перрон');wait('s.x===33&&s.y===18&&!target')
            city();tap('Запечатанный ящик');wait('s.x===39&&s.y===23&&!target')
            city();tap('Подойти: Рельсовый гончий');wait('s.x===38&&s.y===22&&!target')
            city();tap('Сразиться: Рельсовый гончий');wait('s.rain.run?.foe==="railhound"')
            assert pg.locator('#rain76').get_by_text('Рывок вдоль правого рельса',exact=True).is_visible()
            for i,move in enumerate(('Блок','Блок','Ответный удар')*3,1):
                tap(move);wait('s.rain.run.rev==='+str(i))
            wait('s.rain.run.result==="won"')
            tap('Вернуться в город')
            tap('Запечатанный ящик');wait('s.x===39&&s.y===23&&!target')
            city();tap('Забрать груз');wait('s.rain.depot81.cargo==="held"')
            tap('Грузовой обход');wait('s.x===34&&s.y===25&&!target')
            city();tap('Отнести ящик Золе');wait('s.x===25&&s.y===22&&!target')
            city();tap('Сдать груз Золе')
            wait('s.rain.depot81.cargo==="delivered"&&s.xp===30&&s.quest==="new"')
            assert pages==[url+'/'],pages
            pg.reload();wait('s.x===25&&s.y===22&&s.rain.depot81.cargo==="delivered"')
            pg.set_viewport_size(dict(width=568,height=320));city()
            assert pg.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Депо: вход ногами без квеста, верхний перрон и грузовой обход, бой, доставка Золе и запись после перезагрузки.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
