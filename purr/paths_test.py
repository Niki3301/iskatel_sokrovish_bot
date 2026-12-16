from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'paths.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        errors=[]
        def join():
            p=br.new_page(viewport={'width':390,'height':650},has_touch=True,is_mobile=True)
            p.set_default_timeout(9500)
            p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(http.server_port))
            p.wait_for_selector('#combat_strike')
            p.evaluate("document.documentElement.dataset.platform='ya';navigateTo(2,1)")
            p.wait_for_function('()=>s.x===2&&s.y===1&&!walk&&!busy&&!target')
            return p
        p=join()
        p.screenshot(path='/tmp/menu43.jpg')
        for w,h in [(390,650),(320,530),(844,390),(1366,768)]:
            p.set_viewport_size(dict(width=w,height=h))
            p.wait_for_timeout(160)
            if w<=390:
                assert p.locator("#dialogue div button").evaluate("e=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}"),(w,h)
            assert p.evaluate("""()=>[...document.querySelectorAll('#shortcuts button,#stick')].filter(e=>e.offsetWidth).length>=4&&
            [...document.querySelectorAll('#shortcuts button,#stick')].filter(e=>e.offsetWidth).every(e=>{
              const r=e.getBoundingClientRect();
              return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight-parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--ad'))+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
            })"""),(w,h)
        p.set_viewport_size(dict(width=390,height=650))
        p.tap('#openPrefs')
        p.wait_for_selector('#prefsPane')
        p.tap('#backMap')
        p.tap('#powerUp')
        p.wait_for_selector('#archive[open] [data-page="1"][aria-pressed=true]')
        p.tap('#bellClose')
        p.tap('#openShop')
        p.wait_for_selector('#boutique[open]')
        p.tap('#shopClose')
        q=join()
        uid=p.evaluate('s.public_id')
        p.tap('#openChat')
        p.fill('#chatRoom input','Привет из леса!')
        p.tap('#chatRoom button')
        for page in [p,q]:
            page.wait_for_function("id=>speech.get(id)?.text==='Привет из леса!'",arg=uid)
        q.screenshot(path='/tmp/bubble43.jpg')
        assert q.evaluate('id=>remotePlayers.has(id)',uid)
        assert p.evaluate("""()=>{let old=s;try{s={region:'city',x:-2,y:4};target={x:-2,y:6};
         const steps=routeSteps();return steps.length===4&&steps.every(([x,y])=>!solid('city',x,y))}finally{s=old;target=null}}""")
        q.wait_for_function("()=>!speech.size")
        assert not errors,errors
        print('Four shortcuts, route, two players and speech expiry OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
