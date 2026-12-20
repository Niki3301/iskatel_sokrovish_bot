"""Travel without a reload, play two boss approaches and watch the market update."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'canals.db'
        carrier=server.migrate(dict(server.fresh(),x=44,y=23,dam82={'stage':'checked'}))
        explorer=server.migrate(dict(server.fresh(),x=49,y=22,coins=30))
        with server.db() as c:
            c.executemany('INSERT INTO players VALUES (?,?)',[(k,json.dumps(s)) for k,s in [('explorer',explorer),('carrier',carrier)]])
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
                p.goto(url);wait(p,'!!s.rain.canals83')
                return p
            def wait(p,expr):
                try:p.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+expr+')',timeout=45000)
                except Exception:
                    print('Failed condition',expr,p.evaluate("({x:s?.x,y:s?.y,target,busy,walk,dam:s?.rain?.dam82,canals:s?.rain?.canals83,msg:document.querySelector('#msg')?.textContent})"),errors)
                    raise
            def city(p):
                if not p.locator('#rain76').is_visible():p.locator('#rainOpen76').tap()
            def btn(p,label):return p.locator('#rain76').get_by_role('button',name=label,exact=True)
            def tap(p,label):btn(p,label).tap()
            def walk(p,label,x,y):
                print('Walking',label,x,y);city(p);tap(p,label);wait(p,f's.x==={x}&&s.y==={y}&&!target')
            a=page('explorer',390,760)
            b=page('carrier',690,360)
            walk(a,'Вход в Нижние каналы',49,16)
            assert a.evaluate("s.quest==='new'&&s.rain.quarter==='canals'&&solid('cradle',43,11)")
            walk(a,'Северная лестница каналов',48,7)
            assert a.evaluate("!s.rain.won.includes('canal_maw')")
            walk(a,'След Пушка: медная чешуйка',49,14)
            city(a);tap(a,'Пушок: осмотреть след');wait(a,'s.rain.canals83.trail===1')
            walk(a,'След Пушка: гнездо на крыше',49,10)
            city(a);tap(a,'Пушок: осмотреть след');wait(a,'s.rain.canals83.trail===2')
            city(a)
            assert btn(a,'Купить зелье · 12 монет').is_visible()
            city(b);tap(b,'Передать запчасти мастеру');wait(b,'s.rain.dam82.water==="low"')
            a.bring_to_front();wait(a,'s.rain.canals83.price===8')
            btn(a,'Купить зелье · 8 монет').wait_for()
            tap(a,'Купить зелье · 8 монет');wait(a,'s.rain.canals83.bought&&s.coins===22')
            walk(a,'Подойти: Челюсть каналов',46,9)
            city(a)
            assert btn(a,'В бой с улицы').is_enabled()
            assert btn(a,'Ударить из тоннеля').is_disabled()
            tap(a,'Зайти с крыши');wait(a,'s.rain.run?.approach==="roof"&&s.rain.run.lane===0')
            assert a.locator('#rain76').get_by_text('Противник открыт',exact=True).is_visible()
            for i,move in enumerate(('Удар','Удар','Блок','Удар','Ответный удар','Блок','Удар','Ответный удар'),1):
                tap(a,move);wait(a,f's.rain.run.rev==={i}')
            wait(a,'s.rain.run.result==="won"&&s.coins===44')
            tap(a,'Вернуться в город')
            a.set_viewport_size(dict(width=690,height=360))
            city(a);assert a.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            walk(a,'Тоннель под каналом',43,11)
            wait(a,'s.rain.canals83.tunnel')
            a.reload();wait(a,'s.x===43&&s.y===11&&s.rain.canals83.trail===2&&s.rain.canals83.bought&&s.coins===44')
            # Travel back via the market; defeated monsters are only listed when nearby.
            walk(a,'Лавка Канатницы',49,9)
            a.locator('canvas#map, canvas').first.wait_for()
            a.evaluate("navigateTo(46,9)")  # destination-only; normal pathfinder and server movement
            wait(a,'s.x===46&&s.y===9&&!target')
            city(a);tap(a,'Тренировка: Ударить из тоннеля')
            wait(a,'s.rain.run?.approach==="tunnel"&&s.rain.run.hp===42&&s.rain.run.forecast.pattern==="wide"')
            assert not errors,errors
            print('0.83: Нижние каналы без загрузки, свободный выход, два следа, смена цены, победа с крыши, открытие тоннеля, второй подход после reload, landscape.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
