from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'night.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':650},has_touch=True,is_mobile=True)
        p.set_default_timeout(6500)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.evaluate("document.documentElement.dataset.platform='ya'")
        p.screenshot(path='/tmp/intro42.jpg')
        p.tap('#combat_block')
        p.wait_for_function('()=>s.daily.guard&&!busy')
        p.wait_for_timeout(480)
        p.tap('#combat_strike')
        p.wait_for_selector('#combat_spare')
        p.screenshot(path='/tmp/fight42.jpg')
        for w,h in [(390,650),(320,530),(844,390),(1366,768)]:
            p.set_viewport_size(dict(width=w,height=h))
            p.wait_for_timeout(100)
            if w==844:p.screenshot(path='/tmp/ls42.jpg')
            assert p.evaluate("""()=>{
               const a=[...document.querySelectorAll('#combatPad button,#stick,#tools button')].filter(e=>e.offsetWidth);
               return a.every(e=>{
                const r=e.getBoundingClientRect();
                return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight-parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--ad'))+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
               })
            }"""),(w,h)
        p.tap('#combat_spare')
        p.wait_for_function("()=>s.first_night==='spare'&&!busy")
        p.reload()
        p.wait_for_function("()=>s?.first_night==='spare'")
        assert p.is_hidden('#combatPad')
        p.tap('#route button')
        p.wait_for_selector('#dialogue')
        assert 'пощадил' in p.inner_text('#dialogue')
        assert not errors,errors
        print('Ambush, block, hit, mercy, persistence, dialogue and controls OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
