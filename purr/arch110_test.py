"""A fresh mobile player walks to the chapel and enters the City through the real Old Arch."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'arch.db'
        server.SAVE_KEY=os.urandom(32)
        h=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,reduced_motion='reduce')
        steps=[];errors=[]
        def record(req):
            if req.method=='POST' and req.url.endswith('/act'):
                data=req.post_data_json
                if data and data.get('kind')=='move':
                    steps.append((data['dx'],data['dy']))
        p.on('request',record)
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        try:
            p.goto('http://127.0.0.1:'+str(h.server_port),wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s.rain&&!busy')
            assert p.evaluate('()=>s.x===0&&s.y===0&&s.quest==="new"&&!s.rain.entries.length')
            assert p.evaluate("""()=>archFootpath110.every(([x,y])=>!solid('cradle',x,y))&&
                 solid('cradle',10,12)&&Object.keys(rainMap76.entries).join(',')==='north,west,gate'""")
            p.locator('#pathsOpen79').tap()
            p.locator('#path79 [data-path79="chapel"]').tap()
            p.wait_for_function('()=>s.x===9&&s.y===12&&!target&&!busy',timeout=45000)
            assert len(steps)>=21 and (sum(dx for dx,dy in steps),sum(dy for dx,dy in steps))==(9,12),steps
            assert all(abs(dx)+abs(dy)==1 for dx,dy in steps),steps
            assert p.evaluate('()=>s.quest==="new"&&!s.rain.entries.length&&document.querySelectorAll("dialog[open]").length===0')
            before=p.evaluate('()=>JSON.stringify([s.x,s.y,s.quest,s.xp,s.coins,s.inventory,s.rain.entries])')
            # Tap the marker at its actual viewport position, not a JS shortcut.
            x,y=p.evaluate("""()=>{
                paint();
                const pt=points.find(p=>p.o.arch110);
                const el=c.getBoundingClientRect();
                const [a,b]=pt.rect?[(pt.rect[0]+pt.rect[2])/2,(pt.rect[1]+pt.rect[3])/2]:[pt.a,pt.b-18];
                return [el.x+(c.width/2+(a-camera.x)*camera.k)*el.width/c.width,
                        el.y+(c.height/2+(b-camera.y)*camera.k)*el.height/c.height];
            }""")
            p.wait_for_function('()=>!!chapelPaint111');
            p.screenshot(path='/tmp/purr-arch111-integrated.png')
            p.touchscreen.tap(x,y)
            p.locator('#arch110 #archClue110').wait_for()
            p.set_viewport_size(dict(width=844,height=390))
            p.locator('#arch110 [data-arch-route="west"]').wait_for()
            assert p.locator('#arch110').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            assert p.evaluate('()=>JSON.stringify([s.x,s.y,s.quest,s.xp,s.coins,s.inventory,s.rain.entries])')==before
            p.screenshot(path='/tmp/purr-arch110-clue-landscape.png')
            old=len(steps)
            p.locator('#arch110 [data-arch-route="west"]').tap()
            p.wait_for_function('()=>s.x===12&&s.y===14&&!target&&!busy&&s.rain.entries.length',timeout=20000)
            suffix=steps[old:]
            assert len(suffix)==5 and (sum(dx for dx,dy in suffix),sum(dy for dx,dy in suffix))==(3,2),suffix
            assert p.evaluate('()=>s.quest==="new"&&s.region==="cradle"')
            p.reload()
            p.wait_for_function('()=>started&&s.x===12&&s.y===14&&s.quest==="new"&&s.rain.entries.length')
            assert not errors,errors
            print('Fresh mobile: 21 one-tile moves to the chapel, clue tapped on the map in portrait, rotated in-place, 5 one-tile moves to Old Arch, saved entry verified after reload.')
        finally:
            br.close();h.shutdown();h.server_close()

if __name__=='__main__':run()
