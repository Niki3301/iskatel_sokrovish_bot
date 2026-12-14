"""Browser-level checks for the Ember pack."""
import tempfile, os
from pathlib import Path
from smoke import start,server,storage
from playwright.sync_api import sync_playwright

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        server.SAVE_KEY=os.urandom(32)
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        page.set_default_timeout(5000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+str(http.server_port))
        def wait(expr):
            for _ in range(100):
                if page.evaluate(expr):return
                page.wait_for_timeout(50)
            raise AssertionError((expr,errors))
        page.tap('#sound')
        page.tap('#emberStart')
        page.wait_for_selector('#lanes button:enabled')
        page.screenshot(path='/tmp/ember-battle.png')
        for n in range(8):
            page.tap('#lanes button:enabled')
            wait(f's.embers.step==={n+1}&&!busy')
            if n==3:
                page.reload()
                page.wait_for_selector('#lanes button:enabled')
                page.tap('#sound')
        assert page.evaluate('s.embers.won&&s.coins===12&&s.xp===15')
        page.tap('#route button')
        wait('s.x===2&&s.y===1&&!busy&&!walk')
        page.tap('#dialogue div button')
        assert page.evaluate('lineNo===1&&soundOn&&audio.state==="running"')
        page.screenshot(path='/tmp/ember-talk.png')
        page.get_by_text('Помочь Лиске',exact=True).tap()
        wait('s.quest==="help"&&!busy')
        assert 'Спасибо' in page.inner_text('#dialogue')
        page.tap('[data-tab=hero]')
        page.tap('#trySkin')
        assert page.is_visible('#outfit')
        page.tap('#outfit')
        assert not page.evaluate('preview')
        for i in range(5):
            page.evaluate("""i=>{const n=cast[i];Object.assign(s,{region:n.zone,x:n.x,y:n.y});render()}""",i)
            assert page.inner_text('#dialogue strong')==page.evaluate('cast['+str(i)+'].name')
            page.tap('#dialogue div button')
        assert not errors,errors
        print('Ember battle, reload, sound, dialogues and outfit passed')
        br.close()
        http.shutdown()
if __name__=='__main__':run()
