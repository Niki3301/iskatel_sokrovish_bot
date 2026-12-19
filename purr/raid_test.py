"""Two phone sessions, a shared warning, parry, victory and saved payout."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
from time import time

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'raid.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            a,b=[br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True) for _ in range(2)]
            errors=[]
            for page in [a,b]:
                page.set_default_timeout(11000)
                page.on('pageerror',lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{http.server_port}')
                page.wait_for_function('()=>started')
            with server.db() as c:
                for token,payload in c.execute('SELECT token,state FROM players').fetchall():
                    s=json.loads(payload)
                    s.update(x=6,y=5,coins=0,hp=100,first_night='flee',wild_at=time()+120,pack=[])
                    c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),token))
            with server.lock:
                server.raid.update(hp=24,turn=1,ready=0,contributors={})
            for page in (a,b):
                page.reload()
                page.wait_for_function('()=>started&&raidState?.turn===1&&s.x===6')
                page.locator('#raidAction').tap()
                assert page.get_by_role('button',name='Парировать').is_disabled()
            a.get_by_role('button',name='Ударить',exact=True).tap()
            a.wait_for_function('()=>raidState.turn===2 && !busy')
            b.wait_for_function('()=>raidState.turn===2')
            b.set_viewport_size({'width':568,'height':320})
            assert b.get_by_role('dialog',name='Круг Древнего зверя').is_visible()
            assert b.evaluate("()=>$('raidBook63').getBoundingClientRect().bottom<=innerHeight")
            b.get_by_role('button',name='Парировать').tap()
            b.wait_for_function('()=>raidState.hp===0 && s.coins>0')
            a.wait_for_function('()=>raidState.hp===0 && s.coins>0')
            assert a.evaluate('s.hp<100 && s.raid_hit===15')
            assert b.evaluate('s.hp===100 && s.raid_hit===9')
            assert a.get_by_text('Зверь повержен.',exact=False).is_visible()
            retry=b.request.post(f'http://127.0.0.1:{http.server_port}/act',
                                 data=dict(kind='raid_guard',round=1,turn=2))
            assert retry.status==400 and retry.json()['error']=='Зверь уже повержен.'
            b.get_by_role('button',name='Выйти с арены').tap()
            assert not b.locator('#raidBook63').is_visible()
            b.reload()
            b.wait_for_function('()=>started && s.coins===1 && raidState?.hp===0')
            for page in [a,b]:
                assert page.evaluate("()=>s.village.trophies.raid==='held'")
            with server.db() as c:
                for token,payload in c.execute('SELECT token,state FROM players').fetchall():
                    s=json.loads(payload)
                    s.update(x=0,y=0)
                    s['village'].update(choices={'cradle':0},maps={'cradle':{'level':1}},
                                        levels={'forge':1})
                    c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),token))
            b.reload()
            b.wait_for_function('()=>started && s.x===0')
            b.tap('#huntOpen')
            b.locator('#huntBook').get_by_text('Дом',exact=True).tap()
            names=['Кожа · Плащ','Сталь · Коготь','Оберег · Лес']
            for count,name in enumerate(names,1):
                b.get_by_role('button',name='Создать: '+name,exact=True).tap()
                b.wait_for_function('n=>s.loot.length===n&&!busy',arg=count)
            b.get_by_text('рецепт выполнен',exact=False).last.wait_for()
            for item in b.evaluate('()=>s.loot'):
                equip=b.request.post(f'http://127.0.0.1:{http.server_port}/act',
                                    data=dict(kind='equip_loot',id=item['id']))
                assert equip.status==200
            repeat=b.request.post(f'http://127.0.0.1:{http.server_port}/act',
                                  data=dict(kind='village',op='craft_trophy',zone='cradle',
                                            recipe='raid',rev=b.evaluate('()=>s.village.rev')))
            assert repeat.status==400
            b.reload()
            b.wait_for_function('()=>started && s.loot.length===3 && Object.keys(s.equipped_loot).length===3')
            assert b.evaluate("()=>lootTotals62(s.loot).attack===11 && lootTotals62(s.loot).armor===8")
            assert b.evaluate("()=>Object.values(s.village.trophies).every(v=>v==='used')")
            assert a.evaluate("()=>s.loot.length===0 && s.village.trophies.raid==='held'")
            assert not errors,errors
            print('Two separate sessions: shared raid, independent trophies, three mobile recipes, replay rejection and persistence passed')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
