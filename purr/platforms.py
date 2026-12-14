"""Local SDK contract checks. No platform credentials or external writes."""
from smoke import *
from http.server import SimpleHTTPRequestHandler
from functools import partial
from zipfile import ZipFile
from io import BytesIO

def check():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        server.SAVE_KEY=os.urandom(32)
        http=start()
        url='http://127.0.0.1:'+str(http.server_port)
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page()
        page.set_default_timeout(5000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://telegram.org/**',lambda route:route.fulfill(content_type='application/javascript',body='window.Telegram={WebApp:{ready(){window.loaded=true},expand(){window.expanded=true}}}'))
        page.goto(url+'/telegram')
        page.wait_for_selector('#route button')
        assert page.evaluate('loaded&&expanded')
        data=page.request.get(url+'/PURR-Yandex.zip').body()
        ZipFile(BytesIO(data)).extractall(temp)
        api=Path(temp)/'client.js'
        api.write_text(api.read_text().replace('https://purr-rebirth-alpha.onrender.com',url))
        shell=server.ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=temp))
        threading.Thread(target=shell.serve_forever,daemon=True).start()
        server.YANDEX_ORIGIN='http://127.0.0.1:'+str(shell.server_port)
        page.route('**/sdk.js',lambda route:route.fulfill(content_type='application/javascript',body="""
          window.hooks={};window.YaGames={init:async()=>({
            getStorage:async()=>localStorage,on:(n,cb)=>hooks[n]=cb,
            features:{LoadingAPI:{ready(){window.ready=true}},GameplayAPI:{start(){window.active=true},stop(){window.active=false}}}
          })};
        """))
        page.goto(server.YANDEX_ORIGIN)
        page.wait_for_selector('#route button')
        assert page.evaluate('ready&&active')
        page.evaluate('hooks.game_api_pause()')
        assert page.evaluate('paused&&!active')
        page.evaluate('hooks.game_api_resume()')
        assert page.evaluate('!paused&&active')
        pid=page.evaluate('s.public_id')
        page.reload()
        page.wait_for_selector('#route button')
        assert page.evaluate('s.public_id')==pid
        page.route(url+'/state',lambda r:r.abort())
        page.reload()
        page.wait_for_selector('#practice')
        assert page.evaluate('practice&&ready&&active')
        from moon_test import dream
        dream(page,True)
        page.click('#emberStart')
        page.wait_for_selector('#battle:visible button:enabled')
        for n in range(8):
            page.click('#lanes button:enabled')
            page.wait_for_function(f'()=>s.embers.step==={n+1}&&!busy')
        page.click('#route button')
        page.wait_for_function('()=>s.x===2&&s.y===1&&!walk')
        page.get_by_text('Помочь Лиске',exact=True).click()
        page.click('#route button')
        page.wait_for_function('()=>s.x===-3&&s.y===2&&!walk')
        for hp in (23,11,0):
            page.locator('#actions button').filter(has_text='Атаковать').first.click()
            page.wait_for_function(f'()=>!busy&&s.wolf==={hp}')
        assert page.evaluate('s.wolf===0&&s.embers.won')
        page.unroute(url+'/state')
        if not page.is_visible('#practice button'):page.click('#practice summary')
        page.click('#practice button')
        page.wait_for_selector('#route button')
        assert page.evaluate('!practice&&s.wolf===35&&!s.embers.won&&s.public_id')==pid
        page.route('**/sdk.js',lambda r:r.fulfill(content_type='application/javascript',body='window.YaGames={init:async()=>{throw Error("offline")}}'))
        page.route('**/ember/world.json',lambda r:r.abort())
        page.reload()
        page.wait_for_selector('#practice')
        assert page.evaluate('practice&&started&&s.wolf===35')
        from trail_test import peaceful
        peaceful(page,False)
        assert not errors,errors
        print('Telegram and Yandex SDK mocks passed')
        br.close()
        shell.shutdown()
        http.shutdown()
if __name__=='__main__':check()
