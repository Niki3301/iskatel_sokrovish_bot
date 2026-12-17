from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'ranges.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=2)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.evaluate('navigateTo(2,1)')
        p.wait_for_function('()=>s.x===2&&s.y===1&&!walk&&!busy&&!target')
        p.tap('#huntOpen')
        p.locator('.ranges54').scroll_into_view_if_needed()
        p.wait_for_timeout(370)
        p.screenshot(path='/tmp/Grounds54.png')
        p.get_by_text('Автопоиск и бой',exact=True).tap()
        p.wait_for_function('()=>tracker54!==null')
        p.wait_for_function('()=>!tracker54&&!busy&&s.hunts.chain?.count>=1',timeout=20000)
        assert p.evaluate('s.daily.kills===0&&s.pack.some(m=>m.hp>0&&m.hp*2<=m.max)')
        p.tap('#huntOpen')
        p.locator('.routes54 button').first.tap()
        p.wait_for_function('()=>s.y===-17&&!target&&!walk',timeout=26000)
        p.wait_for_timeout(750)
        assert p.evaluate('s.pack.length===32&&s.pack.filter(m=>m.species!==undefined).length===20')
        p.screenshot(path='/tmp/Forest54.png')
        p.tap('#zoom')
        p.wait_for_timeout(500)
        p.screenshot(path='/tmp/Map54.png')
        p.reload()
        p.wait_for_function('()=>s?.pack?.length===32&&s.y===-17')
        assert not errors,errors
        print('Tracker, mercy, navigation and reload OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
