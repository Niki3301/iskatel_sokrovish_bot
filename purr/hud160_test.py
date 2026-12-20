"""Corner HUD real touch, compact landscape and platform banner acceptance."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'hud160.db'
        server.SAVE_KEY=os.urandom(32)
        h=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        try:
            p.goto('http://127.0.0.1:'+str(h.server_port),wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s.rain&&!busy')
            for platform,size in [
                 ('web',(390,844)),('web',(320,568)),
                 ('web',(844,390)),('web',(568,320)),('ya',(568,320))]:
                p.set_viewport_size(dict(width=size[0],height=size[1]))
                p.evaluate('(value)=>document.documentElement.dataset.platform=value',platform)
                assert p.evaluate("""()=>{
                  const box=e=>e.getBoundingClientRect(),data=id=>box($(id)),w=innerWidth,h=innerHeight;
                  const [status,map,goal,stick,orb,canvas]=['status160','compass56','play','stick','combat_strike','world'].map(data);
                  const ad=parseFloat(getComputedStyle(document.body).getPropertyValue('--ad'))||0;
                  const hit=(r,e)=>e.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
                  const allInside=[status,map,goal,stick,orb].every(r=>r.left>=0&&r.right<=w&&r.top>=0&&r.bottom<=h-ad);
                  const center=document.elementFromPoint(w/2,h/2);
                  return allInside&&status.left<w*.1&&map.left<w*.4&&map.top<h*.5&&goal.left+goal.width/2>w*.58&&
                    stick.left<w*.1&&orb.right>w*.86&&stick.bottom>h*.55&&orb.bottom>h*.55&&stick.width>=60&&orb.width>=44&&
                    hit(stick,$('stick'))&&hit(map,$('compass56'))&&hit(orb,$('combat_strike'))&&
                    canvas.width>=w-1&&canvas.height>=h-1&&center?.id==='world'&&
                    document.documentElement.scrollWidth<=w;
                }"""),(platform,size)
            p.evaluate("()=>document.documentElement.dataset.platform='web'")
            p.set_viewport_size(dict(width=390,height=844))
            p.locator('#compass56').tap()
            p.wait_for_function('()=>!zoomed')
            p.locator('#lens56 button:nth-child(2)').tap()
            p.wait_for_function('()=>zoomed')
            p.locator('nav [data-tab="hero"]').tap()
            assert p.locator('#hero').is_visible()
            p.locator('#backMap').tap()
            p.locator('#pathsOpen79').tap()
            assert p.locator('#path79 [data-path79="duel"]').is_visible()
            p.locator('#path79 form button').tap()
            assert not errors,errors
            print('HUD passes at 390×844, 320×568, 844×390 and 568×320: full-size playfield, clear center, real minimap zoom, accessible corner controls, Yandex ad reserve.')
        finally:
            br.close();h.shutdown();h.server_close()

if __name__=='__main__':run()
