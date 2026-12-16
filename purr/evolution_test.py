from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        server.DB = Path(tmp)/'evolution.db'
        http = start()
        br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p = br.new_page(viewport=dict(width=390, height=760),has_touch=True,is_mobile=True)
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        url = 'http://127.0.0.1:'+str(http.server_port)
        p.goto(url)
        p.wait_for_selector('#combat_strike')
        p.wait_for_function("()=>hdAsset('hero')&&hdAsset('environment')&&hdAsset('ui')")
        p.wait_for_function("()=>['a','b','c','d'].map(k=>hdAsset(k)).every(Boolean)")
        p.tap('#sound')
        p.wait_for_function("()=>Object.keys(hdSounds).length===9")
        assert p.evaluate("async()=> (await Promise.all(Object.keys(hdSounds).map(hdAudio))).every(b=>b?.duration>0)")
        assert p.evaluate("()=>Array.from({length:16},(_,i)=>hdBeast(i,56)).every(Boolean)")
        p.goto(url+'/?classic=1')
        p.wait_for_function("()=>s&&sheet('hero')")
        assert p.evaluate("()=>!hdAsset('hero')&&!hdImages.size")
        assert not errors, errors
        br.close()
        http.shutdown()

if __name__ == '__main__':
    run()
