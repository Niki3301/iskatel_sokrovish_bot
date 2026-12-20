"""Touch test through city journal, persisted craft and independent ranked arena."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'gear.db'
        me=server.migrate(dict(server.fresh(),x=15,y=13,name='Мох',coins=45))
        me['rain76']['won']=['siren']
        with server.db() as c:
            c.execute('INSERT INTO players VALUES (?,?)',('journal-lab',json.dumps(me)))
            c.execute('INSERT INTO arena_rank_stats (actor,name,score,games,wins,draws) VALUES (?,?,?,?,?,?)',
                      ('journal-lab','Мох',1100,8,5,0))
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320))]
        errors=[]
        try:
            def boot(p):
                p.wait_for_function('()=>started&&!!s.rain')
            def wait(p,cond):
                p.wait_for_function('()=>started&&!busy&&!rainBusy76&&('+cond+')',timeout=45000)
            def city():
                a.locator('#rainOpen76').tap()
                a.locator('#rain76').wait_for()
                if not a.locator('.rainJournal78').evaluate('(e)=>e.open'):
                    a.locator('.rainJournal78 summary').tap()
            def tap(selector):
                a.locator('#rain76 [data-rain-key="'+selector+'"]').tap()
            for p in (a,b):
                p.set_default_timeout(12000)
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
            a.context.add_cookies([dict(name='purr',value='journal-lab',url=url)])
            a.goto(url);boot(a);city()
            for i,(x,y) in enumerate(((15,13),(21,12),(24,14))):
                if i:
                    tap('goto-roof')
                    wait(a,f's.x==={x}&&s.y==={y}&&!target')
                    city()
                tap('scout-roof')
                wait(a,'s.rain.gear78.trails[0].step==='+str(i+1))
            assert a.locator('.rainJournal78').get_by_text('Медный след · 3/3').is_visible()
            tap('gear-forge');wait(a,'s.x===24&&s.y===22&&!target');city()
            for k in ('belt','claw'):
                tap('craft-'+k)
                wait(a,'Boolean(s.rain78.crafted.'+k+')')
                tap('equip-'+k)
                wait(a,'Object.values(s.equipped_loot).includes(s.rain78.crafted.'+k+')')
            assert a.locator('.rainJournal78').get_by_text('Медный дозор · действует').is_visible()
            a.reload();boot(a);city()
            assert a.locator('.rainJournal78').get_by_text('Коллекция · 2/6 выковано').is_visible()
            a.locator('#rain76').evaluate('(e)=>e.close()')
            a.evaluate('()=>navigateTo(15,13)')
            wait(a,'s.x===15&&s.y===13&&!target')
            a.locator('#rainOpen76').tap()
            tap('scout');wait(a,'s.rain.run?.foe==="scout"')
            tap('guard');wait(a,'s.rain.run?.rev===1')
            tap('strike');wait(a,'s.rain.run?.rev===2')
            assert a.locator('#rain76').get_by_text('Медный дозор +4',exact=False).is_visible()
            assert a.evaluate('()=>s.rain.run.hp')==6
            tap('rain_leave');wait(a,'!s.rain.run')
            a.set_viewport_size(dict(width=568,height=320))
            assert a.locator('#rain76').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            a.locator('#rain76').evaluate('(e)=>e.close()')
            b.goto(url);boot(b)
            for p in (a,b):
                p.locator('[data-tab=team]').tap()
                p.locator('#arenaOpen73').tap()
                p.wait_for_function('()=>!!arena73')
            assert a.locator('.arenaMark78').inner_text()=='◇ Коготь арены · знак профиля, без бонусов'
            assert not b.locator('.arenaMark78').count()
            for p in (a,b):
                box=p.locator('#arena73')
                box.get_by_role('button',name='Встать в очередь',exact=True).tap()
            for p in (a,b):
                p.wait_for_function('()=>arena73.match?.phase==="choose"')
                p.locator('#arena73').get_by_role('button',name='Страж',exact=True).tap()
            for p in (a,b):
                p.wait_for_function('()=>arena73.match?.phase==="battle"')
                assert p.evaluate('()=>arena73.match.hp.every(h=>h===36)&&!("gear78" in arena73.match)')
            assert not errors,errors
            print('Два мобильных клиента: разведка, крафт, сохранение, +4 в городе, знак рейтинга, равные 36 HP в рейтинговой дуэли.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
