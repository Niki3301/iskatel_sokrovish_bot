from smoke import sync_playwright, server, storage, tempfile, start, os, Path
from unittest.mock import patch
import night

def run():
    assert not storage.URL
    fresh=server.fresh
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw,patch.object(server,'fresh',lambda:dict(fresh(),x=36,y=0)),patch.object(night,'begin',lambda s:None):
        server.DB=Path(tmp)/'coast.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=755),has_touch=True,is_mobile=True,device_scale_factor=2)
        errors=[]
        p.on('pageerror',lambda e: (print(e,flush=True),errors.append(str(e))))
        p.set_default_timeout(10000)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_function('()=>s?.x===36&&hdImages.get("coast")')
        def shot(name):
            p.wait_for_timeout(1900)
            p.screenshot(path='/tmp/'+name+'56.png')
        shot('Town')
        p.tap('#compass56')
        p.wait_for_function('()=>!zoomed&&paper56!==null')
        shot('Map')
        p.mouse.move(160,338);p.mouse.down();p.mouse.move(228,363,steps=6);p.mouse.up()
        assert p.evaluate('!!focus56&&!zoomed&&!target')
        p.locator('#lens56 button').nth(1).tap()
        p.evaluate('navigateTo(33,-3)')
        p.wait_for_function('()=>s.x===33&&s.y===-3&&!walk&&!target')
        shot('House')
        p.reload()
        p.wait_for_function('()=>s?.x===33&&s.chart.cradle.found.length===1')
        p.evaluate('navigateTo(28,0)')
        p.wait_for_function('()=>s.x===28&&s.y===0&&!walk&&!target',timeout=17000)
        shot('Bridge')
        p.tap('#compass56')
        p.wait_for_function('()=>!zoomed&&points.some(p=>p.o.x===36&&p.o.y===0&&p.rect)')
        coords=p.evaluate('''()=>{const r=c.getBoundingClientRect(),m=points.find(p=>p.o.x===36&&p.o.y===0&&p.rect);return [r.left+r.width/2+(m.a-camera.x)*camera.k*r.width/c.width,r.top+r.height/2+(m.b-camera.y)*camera.k*r.height/c.height]}''')
        p.touchscreen.tap(*coords)
        p.wait_for_function('()=>zoomed&&s.x===36&&s.y===0&&!walk&&!target')
        assert not errors,errors
        print('Navigation, free camera, roof cutaway, discovery and reload OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
