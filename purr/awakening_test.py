"""Play a real press/release, reload and opt-in hunting session against SQLite."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'wild58.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True,device_scale_factor=2)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.on('response',lambda r:errors.append(str(r.status)) if r.url.endswith('/act') and not r.ok else None)
        p.set_default_timeout(10000)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        with server.db() as c:
            s=json.loads(c.execute('SELECT state FROM players').fetchone()[0])
            s.update(first_night='flee',x=-4,y=-2,wild_at=time.time()+50)
            s['pack'][0].update(hp=140,max=140,mode='warn',pattern='bite',strike=time.time()+8)
            c.execute('UPDATE players SET state=?',(json.dumps(s),))
        p.reload()
        p.wait_for_function('()=>s?.pack[0].hp===140&&sheet("fauna0")&&sheet("fauna1")&&sheet("fauna2")')
        assert p.evaluate("""()=>{
          const cv=document.createElement('canvas');cv.width=cv.height=200;
          const ctx=cv.getContext('2d'),frames=new Set();
          for(let b=0;b<12;b++)for(let f=0;f<4;f++){
            ctx.clearRect(0,0,200,200);
            ctx.drawImage(sheet('fauna'+(b>>2)),f*200,(b%4)*200,200,200,0,0,200,200);
            if(!ctx.getImageData(0,0,200,200).data.some((n,i)=>i%4===3&&n>170))return false;
            frames.add(cv.toDataURL());
          }
          return frames.size===48;
        }""")
        p.tap('#combat_strike')
        p.wait_for_function('()=>s.pack[0].turn===1&&!busy&&performance.now()>=combatReady')
        assert p.evaluate('s.pack[0].hp')==128
        btn=p.locator('#combat_strike')
        bounds=btn.bounding_box()
        x,y=bounds['x']+bounds['width']/2,bounds['y']+bounds['height']/2
        touch=p.context.new_cdp_session(p)
        touch.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x,y=y)]))
        p.wait_for_function("()=>$('combat_strike').textContent.includes('Отпусти')")
        if os.getenv('CAPTURE58'):p.screenshot(path='/tmp/charge58.png')
        touch.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        p.wait_for_function('()=>s.wild_hit?.charged&&!busy')
        p.wait_for_timeout(470)
        assert p.evaluate('s.pack[0].turn===2&&s.energy===86&&s.pack[0].hp===100')
        p.evaluate("()=>{$('layout58').value='swap';$('layout58').onchange()}")
        p.reload()
        p.wait_for_function("()=>s?.pack[0].hp===100&&$('combatPad').dataset.layout==='swap'")
        p.tap('#huntOpen')
        p.locator('.field58 summary').tap()
        p.locator('.field58 i').last.wait_for()
        assert p.locator('.field58 i').count()==12
        if os.getenv('CAPTURE58'):
            p.locator('.field58 summary').evaluate("e=>e.scrollIntoView({block:'start'})")
            p.wait_for_timeout(600)
            p.screenshot(path='/tmp/guide58.png')
        p.locator('.full58').tap()
        p.wait_for_function('()=>s.daily.kills===1',timeout=17000)
        p.keyboard.press('Escape')
        p.wait_for_function('()=>!tracker54&&!busy')
        assert not errors,errors
        print('48 unique frames, tap, held strike, reload, layout, guide and automatic kill OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
