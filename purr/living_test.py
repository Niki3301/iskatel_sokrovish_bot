from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'watch.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=680),has_touch=True,is_mobile=True)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        for i in range(16):
            p.wait_for_function('()=>!busy&&!walk&&performance.now()>nextStep')
            p.evaluate("dx=>act({kind:'move',dx,dy:0})",1 if i%2==0 else -1)
        p.wait_for_function('()=>s.watch.raid!==null',timeout=4000)
        p.tap('#huntOpen')
        p.get_by_text('Укрепить · 2 припаса',exact=True).tap(timeout=4000)
        p.wait_for_function('()=>s.watch.raid.helped&&!busy',timeout=4000)
        assert not errors,errors
        print('Patrol, siege and reinforcement OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
