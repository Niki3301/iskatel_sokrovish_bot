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
        p.screenshot(path='/tmp/hunt45.jpg')
        p.get_by_text('Автобой',exact=True).tap()
        p.wait_for_function("()=>s.hunts.run&&s.hunts.run.wave===1")
        p.wait_for_function("()=>s.hunts.run?.crystal&&document.getElementById('huntWave').textContent.includes('Огонь')")
        p.screenshot(path='/tmp/wave50.jpg')
        p.wait_for_function('()=>burstFX!==undefined',timeout=17000)
        try:
            p.wait_for_function("()=>s.hunts.stats.clear===1",timeout=47000)
        except Exception:
            print(p.evaluate("()=>[s.x,s.y,s.hp,s.hunts.stats,s.hunts.run?.wave,s.pack.map(m=>[m.x,m.y,m.hp,m.mode]),huntAuto,document.querySelector('#msg').textContent]"),errors[:2])
            raise
        assert p.evaluate("()=>!s.hunts.run&&s.hunts.stats.shades===8&&s.pack.length===8&&!huntAuto")
        p.tap('#huntOpen')
        p.get_by_text('Забрать 15 монет',exact=True).tap()
        p.wait_for_function("()=>s.hunts.chapter===1&&!busy")
        p.reload()
        p.wait_for_function("()=>s?.hunts?.chapter===1")
        assert not errors,errors[:2]
        print('3 waves and victory, chapter persisted')
        br.close();http.shutdown()

if __name__=='__main__':run()
