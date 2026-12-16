from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'hunt.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=658),has_touch=True,is_mobile=True)
        p.set_default_timeout(7000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.evaluate("""()=>{document.documentElement.dataset.platform='ya';document.documentElement.classList.add('embeddedMobile');navigateTo(2,1)}""")
        p.wait_for_function('()=>s.x===2&&s.y===1&&!walk&&!busy&&!target')
        p.tap('#huntOpen')
        def tap(t):
            p.locator('#huntBook').get_by_text(t,exact=True).tap()
        tap('Тайна')
        p.locator('#huntBody button').first.tap()
        p.get_by_text('Отдать жителям',exact=True).wait_for(timeout=10000)
        p.screenshot(path='/tmp/story46.jpg')
        tap('Отдать жителям')
        p.wait_for_selector('.caveView')
        p.locator('.caveNav button:enabled').first.tap()
        p.wait_for_function('()=>s.depth.revision===1&&!busy')
        p.locator('.caveView').scroll_into_view_if_needed()
        p.screenshot(path='/tmp/cave46.jpg')
        tap('К поселению')
        tap('Вернуться к костру')
        p.get_by_text('Построить · 3 прип.',exact=True).first.tap()
        p.wait_for_function('()=>s.village.levels.farm===1&&!busy')
        p.screenshot(path='/tmp/home46.jpg')
        tap('Пушок')
        tap('Взять с собой')
        assert p.evaluate("()=>lightChoice('pet')===fluff")
        p.tap('#huntOpen')
        tap('Авто ∞')
        p.wait_for_selector('.gift',timeout=20000)
        p.screenshot(path='/tmp/pick46.jpg')
        p.reload()
        p.wait_for_selector('.gift')
        p.locator('.gift').first.tap()
        p.wait_for_function('()=>s.hunts.run.wave===2&&!busy')
        p.tap('#huntOpen')
        tap('Отступить')
        p.wait_for_function('()=>!s.hunts.run&&!busy')
        assert p.evaluate("()=>s.hunts.stats.record===1&&s.village.levels.farm===1&&s.village.choices.cradle===0")
        assert not errors,errors[:2]
        print('Discovery, garden, pet, rift recovery and exit OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
