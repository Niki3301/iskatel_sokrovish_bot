from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'archive.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':650},has_touch=True,is_mobile=True)
        p.set_default_timeout(7500)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        def tap(txt):p.locator('#archive button').filter(has_text=txt).first.tap()
        p.tap('#bellOpen')
        p.screenshot(path='/tmp/story.jpg')
        tap('Сберечь имя')
        p.wait_for_function('()=>s.bell.marks.cradle===0')
        tap('Сила');tap('+1 за 4')
        p.wait_for_function('()=>s.bell.stats.force===1')
        tap('Призыв');tap('Оружие')
        p.wait_for_function('()=>s.bell.album.length===1')
        tap('Дозор');tap('Печать за')
        p.wait_for_function('()=>s.bell.watch>0')
        tap('Башня');tap('Башня · этаж')
        p.wait_for_function('()=>s.bell.battle')
        tap('Автобой')
        p.screenshot(path='/tmp/tower.jpg')
        p.wait_for_function('()=>s.bell.floor===1',timeout=20000)
        p.reload()
        p.wait_for_selector('#bellOpen')
        assert p.evaluate("s.bell.floor===1&&s.loot.length===1&&s.bell.marks.cradle===0&&!watch")
        assert not errors,errors
        print('Story, upgrade, summon, watch, auto tower and reload OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
