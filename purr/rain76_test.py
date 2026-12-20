"""Two physical entrances, saved coordinates, a private two-phase fight and visible district choice."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'rain.db'
        boss=server.migrate(server.fresh())
        boss.update(x=25,y=21)
        boss['rain76']['won']=['siren','warden']
        boss['rain76']['quarters']=['roof','market','forge']
        with server.db() as c:c.execute('INSERT INTO players VALUES (?,?)',('boss-portrait',json.dumps(boss)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,d=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320),(390,750))]
        errors=[]
        try:
            def boot(p):
                p.set_default_timeout(12000)
                p.goto(url)
                p.wait_for_function('()=>started&&!!s.rain')
            def open_city(p):
                p.locator('#rainOpen76').tap()
                p.locator('#rain76').wait_for()
            def tap(p,label):
                p.locator('#rain76').get_by_role('button',name=label,exact=True).tap()
            def wait(p,cond,ms=20000):
                p.wait_for_function('()=>!busy&&!rainBusy76&&('+cond+')',timeout=ms)
            def walk(p,x,y):
                # navigateTo uses the same server movement and collision as tapped landmarks.
                p.evaluate('p=>navigateTo(...p)',[x,y])
                wait(p,f's.x==={x}&&s.y==={y}&&!target&&!walk',ms=35000)
            navi={p:[] for p in (a,b)}
            for p in (a,b,d):p.on('pageerror',lambda e: errors.append(str(e)))
            for p in (a,b):
                p.on('framenavigated',lambda f,p=p: navi[p].append(f.url))
                boot(p);open_city(p)
            tap(a,'Старая арка')
            tap(b,'Северная лестница')
            wait(a,'s.x===12&&s.y===14&&s.rain.entries.includes("Старая арка")&&!target',ms=40000)
            wait(b,'s.x===21&&s.y===10&&s.rain.entries.includes("Северная лестница")&&!target',ms=40000)
            for p in (a,b):
                assert navi[p]==[url+'/'],navi[p]
                assert p.evaluate("()=>s.quest==='new'&&s.region==='cradle'")
                assert p.evaluate("()=>zoomed&&rainVisible76.length>0&&rainVisible76.length<rainMap76.tiles.length")
            walk(a,13,20)
            open_city(a);tap(a,'Открыть шлюз')
            wait(a,'s.rain.gate')
            assert a.evaluate("()=>!solid('cradle',12,20)")
            assert b.evaluate("()=>solid('cradle',12,20)")
            tap(a,'Шлюз')
            wait(a,'s.x===12&&s.y===20&&!target')
            a.reload();wait(a,'started&&s.x===12&&s.y===20&&s.rain.gate&&s.quest==="new"')
            walk(a,11,20)
            assert a.evaluate("()=>s.rain.quarter===null&&s.region==='cradle'")

            d.context.add_cookies([dict(name='purr',value='boss-portrait',url=url)])
            boot(d);open_city(d);tap(d,'Сразиться: Хозяин чёрного дождя')
            wait(d,'s.rain.run?.foe==="storm"')
            assert not b.evaluate('()=>s.rain.run')
            seen=set()
            for _ in range(26):
                raw=d.evaluate('()=>s.rain.run')
                if raw['result']:break
                seen.add(raw['phase'])
                mine=raw['lane'];f=raw['forecast']
                if mine not in f['tiles']:move='Ответный удар' if raw['charge'] else 'Удар'
                elif raw['hero']>f['damage'] and (raw['hp']<=7 or raw['charge'] and raw['hp']<=14):
                    move='Ответный удар' if raw['charge'] else 'Удар'
                elif f['pattern']=='wide':move='Блок'
                elif mine>0 and mine-1 not in f['tiles']:move='Уйти влево'
                elif mine<2 and mine+1 not in f['tiles']:move='Уйти вправо'
                else:move='Блок'
                tap(d,move);wait(d,'s.rain.run?.rev==='+str(raw['rev']+1))
            assert seen=={1,2}
            assert d.evaluate('()=>s.rain.run.result')=='won'
            tap(d,'Вернуться в город')
            tap(d,'Зажечь фонари')
            wait(d,'s.rain.ending==="lanterns"')
            assert b.evaluate('()=>s.rain.ending')==''
            d.reload();wait(d,'started&&s.rain.ending==="lanterns"&&s.x===25&&s.y===21')
            d.set_viewport_size(dict(width=568,height=320));open_city(d)
            assert d.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Два входа без квеста/навигации страницы, личный шлюз, запись координат, две фазы боя и сохранение выбора.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
