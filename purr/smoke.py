"""Run with Playwright, Chromium and a disposable SQLite database."""
import json, tempfile, threading, shutil, os
from pathlib import Path
from playwright.sync_api import sync_playwright
import server, storage

def start():
    http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    return http
def run():
    assert not storage.URL, 'Run with DATABASE_URL unset'
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        server.SAVE_KEY=os.urandom(32)
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
        page=br.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:print(m.text[:320]) if m.type=='error' else None)
        page.set_default_timeout(4500)
        def wait(expr):
            for i in range(100):
                if page.evaluate(expr):return
                page.wait_for_timeout(50)
            raise AssertionError((expr,errors,page.locator("body").inner_text()[:450]))
        page.goto(url)
        page.wait_for_selector('#route button')
        print(page.locator('body').inner_text()[:390])
        page.screenshot(path=str(Path(temp).parent/'purr-mobile.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.click('#route button')
        wait('s.x===2 && s.y===1 && !busy')
        page.get_by_text('Помочь Лиске',exact=True).click()
        wait('s.quest==="help"&&!busy')
        page.reload()
        wait('s?.quest==="help"')
        server.DB=Path(temp)/'after.db'
        page.reload()
        wait('s?.quest==="help"')
        with server.db() as c:
            v=json.loads(c.execute('SELECT state FROM players').fetchone()[0])
            v.update(region='ash',x=4,y=2,ash_guardian=1,weapon='Лунный коготь')
            c.execute('UPDATE players SET state=?',(json.dumps(v),))
        page.reload()
        wait('s?.region==="ash"')
        page.locator('#storyPad .strike').click()
        wait('s.ash_mark&&!busy')
        page.click('#route button')
        wait('s.x===5&&s.y===3&&!busy')
        for n in range(5):
            page.locator('#storyPad .block').click()
            wait('s.guard&&!busy')
            page.locator('#storyPad .strike').click()
            wait('!s.guard&&!busy')
        assert page.evaluate('s.ash_reward&&s.hp>0')
        wait("""(()=>{const icons=[...document.querySelectorAll('#lootPanel canvas.token581')];
            return icons.length===2 && icons.every(c=>c.getContext('2d')
                .getImageData(0,0,c.width,c.height).data.some((v,i)=>i%4===3&&v>200))})()""")
        page.click('#route button')
        wait('s.x===8&&s.y===0&&!busy')
        page.get_by_text('Войти в Ледяные территории',exact=True).first.click()
        wait('s.region==="ice"&&!busy')
        page.set_viewport_size({'width':1366,'height':768})
        page.emulate_media(reduced_motion='no-preference')
        page.reload()
        wait('s?.region==="ice"')
        page.wait_for_timeout(600)
        assert not errors,errors
        print('Mobile, quest, reset recovery, loot, ash boss, ice and desktop passed')
        br.close()
        http.shutdown()
if __name__=='__main__':run()
