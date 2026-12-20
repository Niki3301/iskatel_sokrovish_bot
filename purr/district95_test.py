"""HTTP/browser QA using real route UI and two temporary saved profiles."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path
import district94 as district, raincity

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'lantern.db'
        host=start()
        url=f'http://127.0.0.1:{host.server_port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            def boot(route,x,y):
                with server.db() as c:
                    s=server.migrate(dict(server.fresh(),x=18,y=18))
                    raincity.action(s,dict(kind='lantern94_choose',route=route,rev=0))
                    for point,_,_,choice in district.STEPS[route]:
                        s['x'],s['y']=district.SITES[point][:2]
                        raincity.action(s,dict(kind='lantern94_act',choice=choice,rev=district.state(s)['rev']))
                    s.update(x=x,y=y)
                    c.execute('INSERT INTO players VALUES (?,?)',(route,json.dumps(s)))
                p=br.new_page(viewport=dict(width=690,height=360),is_mobile=True,has_touch=True,reduced_motion='reduce')
                p.context.add_cookies([dict(name='purr',value=route,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.goto(url);wait(p,'!!s.rain')
                return p
            def wait(p,code):p.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+code+')',timeout=45000)
            def city(p):
                if not p.locator('#rain76').is_visible():p.locator('#rainOpen76').tap()
                p.locator('#rain76').wait_for()
                assert p.locator('#rain76').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            def tap(p,label):
                city(p);p.locator('#rain76').get_by_role('button',name=label,exact=True).click()
            def walk(p,label,x,y):
                tap(p,label);wait(p,f's.x==={x}&&s.y==={y}&&!target')
            a=boot('tunnel',20,22)
            assert a.evaluate("()=>{let items=[];rainStructures76(items);return items.filter(x=>x.rainKey?.startsWith('lantern_ferry')).length===2}")
            # From the old outcome site, the map directs the player to a dry landing.
            walk(a,'Пристань у затвора',19,21)
            tap(a,'Переплыть к кузнице · бесплатно')
            wait(a,"s.x===24&&s.y===20&&visual.x===24&&visual.y===20&&s.rain.quarter==='forge'&&s.coins===12")
            a.reload();wait(a,'s.x===24&&s.y===20')
            tap(a,'Переплыть к затвору · бесплатно')
            wait(a,"s.x===19&&s.y===21&&visual.x===19&&visual.y===21&&s.rain.quarter==='market'&&s.coins===12")
            a.locator('#rain76').evaluate('e=>e.close()')
            assert a.evaluate("()=>act({kind:'move',dx:-1,dy:0})")
            wait(a,'s.x===18&&s.y===21')
            b=boot('street',20,18)
            assert not b.evaluate("()=>{let items=[];rainStructures76(items);return items.some(x=>x.rainKey?.startsWith('lantern_ferry'))}")
            tap(b,'Купить лечебную траву · 5 монет')
            wait(b,"s.coins===7&&s.inventory.filter(x=>x==='Лечебная трава').length===1")
            b.reload();wait(b,'s.rain.lantern94.service.sold&&s.coins===7')
            city(b);b.get_by_text('Твоя лечебная трава уже куплена.',exact=True).wait_for()
            print('Landscape: both ferry markers and directions, actual and visual position, reload, exit by foot, one market purchase.')
        finally:br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
