"""Platform viewport and cosmetic purchase contract, without contacting any billing service."""
from smoke import sync_playwright, server, storage, threading, tempfile, Path, os
from http.server import SimpleHTTPRequestHandler
from functools import partial
from io import BytesIO
from zipfile import ZipFile
from build import yandex

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        ZipFile(BytesIO(yandex())).extractall(tmp)
        http=server.ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp))
        threading.Thread(target=http.serve_forever,daemon=True).start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        page.set_default_timeout(4500)
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.route('https://purr-rebirth-alpha.onrender.com/**',lambda r:r.abort())
        page.route('**/sdk.js',lambda r:r.fulfill(content_type='application/javascript',body="""
          window.buys=0;
          window.YaGames={init:async()=>({getStorage:async()=>localStorage,on(){},getPayments:async()=>({
            getCatalog:async()=>[{id:'purr_moon_night',price:'29 YAN',priceCurrencyCode:'YAN'},...['cinder','tide','thorn','eclipse'].map(k=>({id:'purr_'+k,price:'39 YAN',priceCurrencyCode:'YAN'}))],
            getPurchases:async()=>JSON.parse(localStorage.fakeReceipt||'[]'),
            purchase:async({id})=>{buys++;if(!window.testConfirm)throw Error('cancel');localStorage.fakeReceipt=JSON.stringify([...JSON.parse(localStorage.fakeReceipt||'[]'),{productID:id}]);return {productID:id}}
          })})};
        """))
        page.goto('http://127.0.0.1:'+str(http.server_port))
        page.wait_for_selector('#practice')
        for w,h in [(320,568),(390,844),(844,390),(1366,768)]:
            page.set_viewport_size({'width':w,'height':h})
            ad=76 if h<=520 else 104
            page.add_style_tag(content=f'body:after{{content:"Баннер";position:fixed;bottom:0;left:0;right:0;height:{ad}px;background:#721b21;z-index:9000;text-align:center}}')
            page.wait_for_timeout(170)
            page.screenshot(path='/tmp/ui'+str(w)+'.jpg')
            for selector in ['#camp','#zoom','#atelier','#route button','#moonStart','#emberStart']:
                page.locator(selector).scroll_into_view_if_needed()
                rect=page.locator(selector).bounding_box()
                assert rect['y']+rect['height']<=h-ad+1,(w,selector,rect)
            page.tap('#atelier')
            page.wait_for_selector('#buySkin')
            assert page.inner_text('#buySkin')=='Купить · 29 YAN'
            page.locator('#buySkin').scroll_into_view_if_needed()
            rect=page.locator('#buySkin').bounding_box()
            assert rect['y']+rect['height']<=h-ad+1,(w,rect)
            page.tap('#shopClose')
        page.tap('#atelier')
        page.tap('#buySkin')
        assert page.evaluate('buys===1&&!nightOwned&&!wearsNight()')
        page.tap('#recoverSkin')
        page.evaluate('window.testConfirm=true')
        page.tap('#buySkin')
        assert page.evaluate('buys===2&&nightOwned&&wearsNight()&&s.coins===0')
        assert not page.is_visible('#buySkin')
        page.reload()
        page.wait_for_function('()=>nightOwned&&wearsNight()')
        page.tap('#atelier')
        page.tap('#trySkin')
        assert page.evaluate('nightOwned&&!wearsNight()&&buys===0')
        page.evaluate("window.testConfirm=true")
        for k in ['cinder','tide','thorn','eclipse']:
            page.tap('#atelier')
            page.get_by_text('Купить · 39 YAN',exact=True).first.tap()
            page.wait_for_function("k=>selected==='purr_'+k&&!$('boutique').open",arg=k)
        page.reload()
        page.wait_for_function("()=>ownedCases.size===5&&activePalette()&&selected==='purr_eclipse'")
        assert page.evaluate("buys===0&&s.coins===0")
        assert not errors,errors
        print('Banner clearance, prices, cancellation, ownership, restoration and unequip passed')
        br.close();http.shutdown()

if __name__=='__main__':run()
