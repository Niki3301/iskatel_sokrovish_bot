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
        assert not errors,errors
        print('Telegram and Yandex SDK mocks passed')
        br.close()
        shell.shutdown()
        http.shutdown()
if __name__=='__main__':check()
