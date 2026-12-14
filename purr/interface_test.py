"""Check map transforms, tap targets, panels and viewport changes."""
from smoke import start,server,storage
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile, os

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        server.SAVE_KEY=os.urandom(32)
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        page.set_default_timeout(6500)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+str(http.server_port))
        page.wait_for_selector('#route button')
        for w,h in [(320,640),(412,915),(844,390),(1366,768),(390,844)]:
            page.set_viewport_size({'width':w,'height':h})
            for name in ['hero','pack','team','journal','play']:
                page.tap('[data-tab='+name+']')
                assert page.is_visible('#'+name)
                assert page.evaluate('document.body.scrollWidth<=innerWidth && document.querySelector("aside").scrollWidth<=document.querySelector("aside").clientWidth'),(w,name)
            page.wait_for_timeout(120)
            assert page.evaluate('g.getTransform().isIdentity && c.width>0 && c.height>0')
            assert page.evaluate('g.getImageData(c.width/2,c.height/2,1,1).data[3]===255')
        page.tap('#zoom')
        assert page.evaluate('!zoomed')
        page.tap('#zoom')
        page.wait_for_timeout(200)
        x,y=page.evaluate("""()=>{
          const p=points.find(p=>p.o.npc&&p.o.x===2&&p.o.y===1),r=c.getBoundingClientRect();
          return [r.left+r.width*(.5+(p.a-camera.x)*camera.k/c.width),r.top+r.height*(.5+(p.b-20-camera.y)*camera.k/c.height)]
        }""")
        page.touchscreen.tap(x,y)
        page.get_by_text('Помочь Лиске',exact=True).wait_for()
        page.wait_for_timeout(850)
        page.tap('#camp')
        page.wait_for_timeout(2000)
        assert page.evaluate('s.x===0&&s.y===0&&!target')
        assert not errors,errors
        print('5 viewport sizes, 5 tabs, camera, NPC tap and camp passed')
        br.close()
        http.shutdown()

if __name__=='__main__':run()
