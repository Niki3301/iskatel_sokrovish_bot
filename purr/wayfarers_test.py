"""Mobile travel flow, rendering, sound scheduling and reload."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'roads.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True,device_scale_factor=2)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.on('response',lambda r:errors.append(str(r.status)) if r.url.endswith('/act') and not r.ok else None)
        p.set_default_timeout(12000)
        capture=os.getenv('CAPTURE581')
        def screen(name):
            if capture:p.screenshot(path='/tmp/'+name+'581.png')
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        with server.db() as c:
            s=json.loads(c.execute('SELECT state FROM players').fetchone()[0])
            s.update(first_night='flee',wild_at=time.time()+180,hp=51,coins=20)
            c.execute('UPDATE players SET state=?',(json.dumps(s),))
        p.reload()
        p.wait_for_function('()=>s?.journey&&sheet(nature581)&&sheet(goods581)&&started')
        p.tap('#sound')
        p.wait_for_function("()=>soundOn&&concert?.step>0")
        assert p.evaluate("""()=>{
          for(let i=0;i<12;i++)concert.call(i,0,i%2);
          const input=$('ambience581');input.value=0;input.oninput();
          return calls581.length===12&&new Set(calls581.map(x=>x[0])).size===12
        }""")
        p.wait_for_function('()=>concert.ambience.gain.value<.01')
        p.tap('#sound')
        p.wait_for_function("()=>!soundOn&&audio.state==='suspended'")
        screen('map')
        p.tap('#huntOpen')
        p.tap('.road581')
        p.wait_for_selector('[data-site="crate"]')
        p.wait_for_timeout(350)
        screen('roads')
        assert p.evaluate("()=>document.documentElement.scrollWidth<=innerWidth&&$('huntBook').scrollWidth<=$('huntBook').clientWidth+1")
        p.tap('[data-site="crate"]')
        p.tap('[data-go="crate"]')
        p.wait_for_selector('[data-act="smash"]')
        p.tap('[data-act="smash"]')
        p.wait_for_function("()=>!busy&&s.journey.done.includes('crate')&&s.coins===24")
        p.reload()
        p.wait_for_function("()=>s?.journey&&s.coins===24&&s.x===-3")
        p.tap('#huntOpen')
        p.tap('.road581')
        p.tap('[data-site="inn"]')
        p.tap('[data-go="inn"]')
        p.wait_for_selector('[data-act="meal"]')
        p.wait_for_timeout(490)
        screen('inn')
        p.tap('[data-act="meal"]')
        p.wait_for_function("()=>!busy&&s.journey.done.includes('inn')&&s.coins===20&&s.hp===86")
        p.tap('#huntClose')
        p.evaluate("()=>tab('pack')")
        p.wait_for_selector('#equipment canvas')
        assert p.evaluate("""()=>{
          for(const id of [nature581,goods581])for(let n=0;n<16;n++){
            const cv=icon581(id,n,96);
            if(!cv.getContext('2d').getImageData(0,0,192,192).data.some((x,i)=>i%4===3&&x>200))return false;
          }
          return true
        }""")
        p.evaluate("()=>{tab('play');openSite581('')}")
        p.set_viewport_size(dict(width=320,height=568))
        p.wait_for_timeout(350)
        assert p.evaluate("()=>$('huntBook').scrollWidth<=$('huntBook').clientWidth+1")
        assert not errors,errors[:5]
        print('32 sprites, enemy sounds, ambient mixer, route, crate, inn, bag, mobile width and reload OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
