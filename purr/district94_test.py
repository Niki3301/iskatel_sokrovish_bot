"""Actual browser and HTTP server: navigate the three routes and reload."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'lantern.db'
        host=start()
        url=f'http://127.0.0.1:{host.server_port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            def boot(token,wide):
                p=br.new_page(viewport=dict(width=690,height=360) if wide else dict(width=390,height=750),
                           is_mobile=True,has_touch=True,reduced_motion='reduce')
                if token:
                    with server.db() as c:
                        s=server.migrate(dict(server.fresh(),x=18,y=18))
                        c.execute('INSERT INTO players VALUES (?,?)',(token,json.dumps(s)))
                    p.context.add_cookies([dict(name='purr',value=token,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.goto(url);wait(p,'!!s.rain')
                return p
            def wait(p,code):p.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+code+')',timeout=45000)
            def city(p):
                if not p.locator('#rain76').is_visible():p.locator('#rainOpen76').tap()
                p.locator('#rain76').wait_for()
            def tap(p,label):
                city(p);p.locator('#rain76').get_by_role('button',name=label,exact=True).click()
            def walk(p,label,x,y):
                tap(p,label);wait(p,f's.x==={x}&&s.y==={y}&&!target')
            a=boot(None,False)
            walk(a,'Старая арка',12,14)
            walk(a,'К каравану Медных фонарей',18,18)
            b=boot('roof-lab',True)
            c=boot('tunnel-lab',False)
            for p,route,choice,ending,mark in (
              (a,'street','Улица · прикрыть караван','Рынок открыт','lantern_cart'),
              (b,'roof','Крыши · поднять дозор','Дозор поднят','lantern_roof_end'),
              (c,'tunnel','Тоннель · пустить воду','Переправа открыта','lantern_tunnel_end')):
                tap(p,choice);wait(p,f's.rain.lantern94?.route==={json.dumps(route)}')
                if route=='street':
                    walk(p,'Застрявшая телега',20,18)
                    tap(p,'Ударить первым');wait(p,'s.rain.lantern94.step===0&&s.rain.lantern94.rev===2')
                    tap(p,'Прикрыть телегу');wait(p,'s.rain.lantern94.step===1')
                    tap(p,'Ответить ударом');wait(p,'s.rain.lantern94.step===2')
                    tap(p,'Вытолкнуть телегу')
                elif route=='roof':
                    walk(p,'Дозорный колокол',18,14)
                    tap(p,'Короткий звон');wait(p,'s.rain.lantern94.step===1')
                    walk(p,'Ворота на крыше',21,12)
                    tap(p,'Поднять засов')
                else:
                    walk(p,'Спуск к тоннелю',16,21)
                    tap(p,'Открыть малый канал');wait(p,'s.rain.lantern94.step===1')
                    walk(p,'Нижний затвор',20,22)
                    tap(p,'Поднять нижний затвор')
                wait(p,f's.rain.lantern94.outcome==={json.dumps(route)}&&s.coins===12')
                p.locator('[data-lantern94]').get_by_text(ending,exact=True).wait_for()
                p.reload();wait(p,f's.rain.lantern94.outcome==={json.dumps(route)}&&s.coins===12')
                assert p.evaluate("key=>{let items=[];rainStructures76(items);return items.some(x=>x.rainKey===key)}",mark)
                p.set_viewport_size(dict(width=690,height=360))
                city(p)
                assert p.locator('#rain76').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            print('Street, roof, tunnel: physical routes, changed map markers, reward kept after reload, landscape.')
        finally:br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
