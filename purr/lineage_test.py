from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'archive.db'
        original=server.fresh
        server.fresh=lambda:dict(original(),xp=330,skills=['claw','renew'])
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':695},device_scale_factor=2,has_touch=True,is_mobile=True)
        p.set_default_timeout(7500)
        errors=[]
        p.on('pageerror',lambda e: (print(e,flush=True),errors.append(str(e))))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        def tap(txt):p.locator('#archive button').filter(has_text=txt).first.tap()
        p.tap('#powerUp')
        tap('Эволюция')
        p.wait_for_function("()=>hdImages.get('forms')!=null")
        for i in (0,1):
            p.select_option('#branch55',str(i))
            for j in range(3):
                p.locator('.talents55 button').nth(j).tap()
                p.wait_for_function('n=>s.bell.tree.nodes.length===n&&!busy',arg=3*i+j+1)
        p.select_option('#branch55','10')
        assert p.evaluate('s.archive.growth.active')==10
        p.wait_for_function('()=>document.documentElement.scrollWidth<=innerWidth')
        p.wait_for_timeout(350)
        p.screenshot(path='/tmp/Growth55.png')
        p.tap('#bellClose')
        p.reload()
        p.wait_for_function('()=>s?.archive?.growth?.active===10&&hdImages.get("forms")')
        p.wait_for_timeout(450)
        p.screenshot(path='/tmp/Field55.png')
        p.tap('#powerUp')
        tap('Эволюция')
        tap('Сбросить таланты')
        tap('Подтвердить сброс')
        p.wait_for_function('()=>s.archive.growth.active===-1')
        assert not errors,errors
        br.close()
        http.shutdown()
        server.fresh=original

if __name__=='__main__':run()
