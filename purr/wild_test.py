"""Exercise desktop and phone patrols, chest, defence and reward persistence."""
from smoke import sync_playwright,server,storage,tempfile,start,os,Path,json

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'patrol.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':735},is_mobile=True,has_touch=True)
        p.set_default_timeout(8000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#moonStart')
        p.tap('#atelier')
        p.get_by_text('Открыть бесплатно').tap()
        p.wait_for_function('()=>s.daily.sunrise&&!busy')
        money=p.evaluate('s.coins')
        assert 15<=money<=35
        p.reload()
        p.wait_for_function('()=>s&&s.daily.sunrise')
        assert p.evaluate('s.coins')==money
        p.tap('#atelier')
        assert not p.get_by_text('Открыть бесплатно').count()
        assert p.locator('.coffer').count()==5
        p.tap('#shopClose')
        with server.db() as c:
            state=json.loads(c.execute('select state from players').fetchone()[0])
            state.update(x=-4,y=-2,wild_at=0,armor='Жилет',amulet='Руна',weapon='Коготь',xp=220)
            state['pack'][0].update(x=-6,y=-2)
            c.execute('UPDATE players SET state=?',(json.dumps(state),))
        p.reload()
        p.get_by_text('Блок',exact=True).wait_for()
        p.wait_for_function('()=>s.hp<100')
        hp=p.evaluate('s.hp')
        p.get_by_text('Блок',exact=True).tap()
        p.wait_for_function('()=>s.daily.guard===1&&!busy')
        assert p.evaluate('s.hp')==hp
        p.evaluate("""()=>{busy=true;const m=nearestWild();s.x=6;s.y=6;m.x=6;m.y=5;raidState={hp:500};render()}""")
        assert p.is_hidden("#raidAction") and p.is_visible("#combat_strike")
        p.reload()
        p.wait_for_function("()=>s?.daily.guard===1")
        p.set_viewport_size({'width':1366,'height':768})
        p.tap('#atelier')
        p.locator('#vault summary').click()
        p.get_by_text('+12 монет',exact=True).click()
        p.wait_for_function("()=>s.daily.taken.includes('guard')&&!busy")
        assert p.evaluate('s.coins')==money+12
        p.reload()
        p.wait_for_function("()=>s&&s.daily.taken.includes('guard')")
        assert not errors,errors
        print('Patrol, attack, block, daily chest, contract and reload OK')
        br.close();http.shutdown()
if __name__=='__main__':run()
