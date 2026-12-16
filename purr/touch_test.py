"""Regression coverage for the portrait Yandex viewport, gear preview and stick."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        server.DB = Path(tmp)/'stick.db'
        http = start()
        br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p = br.new_page(viewport={'width':390,'height':590},has_touch=True,is_mobile=True)
        p.set_default_timeout(6500)
        errors = []
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#moonStart')
        p.evaluate("document.documentElement.dataset.platform='ya'")
        p.wait_for_selector('#stick')
        session = p.context.new_cdp_session(p)
        def touch(kind, dx=0, dy=0):
            pts=[] if kind in ('touchEnd','touchCancel') else [dict(x=x+dx,y=y+dy)]
            session.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=pts))
        r=p.locator('#stick').bounding_box()
        x,y=r['x']+r['width']/2,r['y']+r['height']/2
        touch('touchStart')
        assert p.evaluate('keys.size===0')
        touch('touchMove',40,0)
        p.wait_for_function("()=>s.x-s.y>=2")
        touch('touchEnd')
        p.wait_for_function('()=>!busy&&!walk&&!driving&&!keys.size')
        stopped=p.evaluate('[s.x,s.y]')
        assert stopped[0]>=1 and stopped[1]<=-1
        p.wait_for_timeout(490)
        assert p.evaluate('[s.x,s.y]')==stopped
        p.wait_for_function("()=>sheet('mid_strides')&&sheet('mid_hero')&&sheet('mid_felines')&&!driving")
        x0,y0=x,y
        x,y=129,310
        touch('touchStart')
        touch('touchMove',20,8)
        p.wait_for_function("()=>stickPointer!==null&&$('stick').style.translate&&running")
        touch('touchEnd')
        p.wait_for_function("()=>!busy&&!driving&&!keys.size")
        assert p.evaluate("!$('stick').style.translate&&visual.x===exactX(s)&&visual.y===exactY(s)")
        x,y=x0,y0
        touch('touchStart',-28,22)
        p.wait_for_function("()=>keys.has('Stick')")
        touch('touchCancel')
        p.wait_for_function('()=>!busy&&!walk&&!driving&&!keys.size&&stickPointer===null')
        p.evaluate("""()=>{
            busy=true;
            Object.assign(s,{name:'Никита',quest:'help',hp:10,x:6,y:6,xp:169,
                armor:'Жилет',weapon:'Коготь',amulet:'Руна',wolf:0,hunt:'active'});
            for(const m of s.pack)if(distanceTo(m)<=1)m.x=0;
            raidState={hp:500,max_hp:500};visual={x:6,y:6,dir:1};render();paint()
        }""")
        for w,h in [(320,568),(390,590),(412,850),(844,390)]:
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_timeout(200)
            assert p.evaluate("""()=>{
                const r=c.getBoundingClientRect(),ad=parseFloat(getComputedStyle(document.body).getPropertyValue('--ad'));
                const rect=id=>$(id).getBoundingClientRect();
                const clear=id=>{
                  const b=rect(id);
                  return b.width>0&&b.bottom<=innerHeight-ad&&b.top>=r.top&&
                    $(id).contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2));
                };
                return Math.abs(r.bottom-innerHeight)<2&&clear('stick')&&clear('raidAction')
                  &&document.elementFromPoint(innerWidth/2,r.top+r.height/2)===c;
            }"""), (w,h)
        p.set_viewport_size({'width':390,'height':590})
        p.tap('#profile')
        p.wait_for_selector('#likeness')
        assert p.inner_text('#heroName')=='Никита'
        assert p.locator('#likeness').evaluate("c=>c.getContext('2d').getImageData(132,151,1,1).data[3]>200")
        frame=p.evaluate('portraitAt')
        p.wait_for_function('t=>portraitAt>t',arg=frame)
        p.tap('[data-pane=skillsPane]')
        assert p.is_visible('#stats') and not p.is_visible('#record')
        p.tap('[data-pane=prefsPane]')
        p.select_option('#stickMode','off')
        p.tap('#backMap')
        assert not p.is_visible('#stick')
        p.reload()
        p.wait_for_selector('#route')
        assert not p.is_visible('#stick')
        assert not errors,errors
        print('Touch movement, cancellation, boss clearance, full viewport, animated hero and preferences OK')
        br.close()
        http.shutdown()

if __name__=='__main__':run()
