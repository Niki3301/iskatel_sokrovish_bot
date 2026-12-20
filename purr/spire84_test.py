"""One real mobile story run. A second player sees no personal signal."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'spire.db'
        me=server.migrate(dict(server.fresh(),x=48,y=7,depot81={'found':True,'cargo':'delivered'}))
        other=server.migrate(dict(server.fresh(),x=49,y=-3))
        with server.db() as c:
            c.executemany('INSERT INTO players VALUES (?,?)',[(k,json.dumps(s)) for k,s in [('traveler',me),('observer',other)]])
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        errors=[]
        try:
            def page(token,width,height):
                p=br.new_page(viewport=dict(width=width,height=height),is_mobile=True,has_touch=True,reduced_motion='reduce')
                p.set_default_timeout(12000)
                p.context.add_cookies([dict(name='purr',value=token,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url);wait(p,'!!s.rain')
                return p
            def wait(p,expr):
                try:p.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+expr+')',timeout=45000)
                except Exception:
                    print('Failed condition',expr,p.evaluate("({x:s?.x,y:s?.y,target,busy,spire:s?.rain?.spire84,msg:document.querySelector('#msg')?.textContent})"),errors)
                    raise
            def city(p):
                if not p.locator('#rain76').is_visible():p.locator('#rainOpen76').tap()
            def tap(p,label):
                p.locator('#rain76').get_by_role('button',name=label,exact=True).tap()
            def walk(p,label,x,y):
                print('Walking',label,x,y)
                city(p);tap(p,label);wait(p,f's.x==={x}&&s.y==={y}&&!target')
            a=page('traveler',390,760)
            b=page('observer',690,360)
            walk(a,'Вход на Световой шпиль',48,6)
            wait(a,'s.rain.quarter==="spire"&&s.quest==="new"')
            walk(a,'Подойти к Наре',48,4)
            city(a)
            assert a.locator('#rain76').get_by_text('Нара: «Зола рассказал о ящике, который ты вернул из Депо».',exact=True).is_visible()
            tap(a,'Выбрать: Союз переправ')
            wait(a,'s.rain.spire84.faction==="ferry"')
            walk(a,'К задаче: Сухая цистерна',50,2)
            city(a);tap(a,'Снять запасную линзу')
            wait(a,'s.rain.spire84.task.key==="cradle"')
            a.set_viewport_size(dict(width=690,height=360))
            assert a.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            walk(a,'К задаче: Гнездо линзы',46,-2)
            city(a);tap(a,'Вставить линзу')
            wait(a,'!s.rain.spire84.task')
            walk(a,'Подняться к огню',49,-3)
            city(a);tap(a,'Зажечь сигнальный огонь')
            wait(a,'s.rain.spire84.lit&&s.coins===18&&s.xp===26')
            assert a.locator('#rain76').get_by_text('Ночная переправа',exact=True).is_visible()
            a.reload();wait(a,'s.x===49&&s.y===-3&&s.rain.spire84.lit&&s.coins===18')
            b.reload();wait(b,'s.x===49&&s.y===-3&&s.rain.spire84&&!s.rain.spire84.lit&&!s.rain.spire84.faction')
            walk(a,'Северная лестница каналов',48,7)
            walk(a,'Лавка Канатницы',49,9)
            city(a)
            assert a.locator('#rain76').get_by_text('Канатница: «Линзу видят с моего причала. Караваны знают, где свернуть».',exact=True).is_visible()
            assert not errors,errors
            print('0.84: переход из каналов без загрузки, память Нары, доставка линзы, личный сигнал и конец второго акта, сохранение, ответ Канатницы, landscape.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
