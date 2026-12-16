from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'frontier.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=680),has_touch=True,is_mobile=True)
        p.set_default_timeout(12000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.wait_for_function("()=>sheet('strides')&&sheet('hero')&&sheet('meadow')")
        p.wait_for_timeout(850)
        p.screenshot(path='/tmp/open48.jpg')
        p.tap('#combat_block')
        p.wait_for_function('()=>s.wild_hit?.apparition===1&&!busy')
        p.wait_for_timeout(390)
        p.screenshot(path='/tmp/mirror48.jpg')
        p.tap('#combat_strike')
        p.wait_for_function('()=>performance.now()>=combatReady&&!busy')
        p.tap('#combat_spare')
        p.wait_for_selector('#huntOpen')
        p.tap('#huntOpen')
        p.get_by_text('Прошлая жизнь · 0/4',exact=True).tap()
        p.get_by_text('Сосновый мыс',exact=False).tap()
        p.wait_for_function('()=>s.y===-11&&s.frontier.lines.length===1&&!busy')
        p.get_by_text('«Я уже стоял у этого костра.»').wait_for()
        p.keyboard.press('Escape')
        p.wait_for_timeout(450)
        p.screenshot(path='/tmp/edge48.jpg')
        p.set_viewport_size(dict(width=1366,height=768))
        p.tap('#zoom')
        p.wait_for_timeout(380)
        p.screenshot(path='/tmp/map48.jpg')
        p.reload()
        p.wait_for_function('()=>s?.y===-11&&s.pack.length===12&&s.frontier.lines.length===1')
        assert not errors,errors
        print('Apparition, touch navigation, outskirts, memory and reconnect OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
