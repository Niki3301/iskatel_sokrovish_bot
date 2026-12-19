"""A phone can rotate while playing or reading a panel without resigning in."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time

PORTRAIT={'width':390,'height':750}
SMALL={'width':568,'height':320}
WIDE={'width':844,'height':390}

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'landscape.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            p=br.new_page(viewport=PORTRAIT,has_touch=True,is_mobile=True,reduced_motion='reduce')
            p.set_default_timeout(12000)
            errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(http.server_port))
            p.wait_for_function('()=>s?.camp&&started')
            with server.db() as conn:
                s=json.loads(conn.execute('SELECT state FROM players').fetchone()[0]);s.update(x=0,y=0,first_night='flee',wild_at=time.time()+180)
                s['village']['choices']['cradle']=0
                conn.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function("()=>s?.first_night==='flee'&&started")
            p.evaluate('window.rotateProbe=1')
            p.tap('#huntOpen')
            p.set_viewport_size(SMALL)
            assert p.evaluate("()=>window.rotateProbe===1&&$('huntBook').open")
            assert p.evaluate("""()=>{
                const r=$('huntBook').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight;
            }""")
            p.tap('#huntClose')
            p.set_viewport_size(WIDE)
            cdp=p.context.new_cdp_session(p)
            box=p.locator('#stick').bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
            cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x,y=y)]))
            cdp.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=x+39,y=y)]))
            p.wait_for_function('()=>s.x-s.y>=1&&stickPointer!==null')
            p.set_viewport_size(PORTRAIT)
            p.wait_for_function("()=>stickPointer===null&&!keys.has('Stick')&&!busy")
            cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
            p.wait_for_function('()=>!driving&&!walk')
            frozen=p.evaluate('[s.x,s.y]')
            p.wait_for_timeout(450)
            assert p.evaluate('[s.x,s.y]')==frozen
            assert p.evaluate('window.rotateProbe')==1
            if os.getenv('CAPTURE61'):
                p.set_viewport_size(WIDE);p.screenshot(path=os.environ['CAPTURE61'])
            with server.db() as conn:
                s=json.loads(conn.execute('SELECT state FROM players').fetchone()[0]);s.update(x=-4,y=-2,field_focus=100,skills=['claw'])
                s['pack'][0].update(hp=200,max=200)
                conn.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function("()=>s?.instinct?.charge===100&&started")
            p.evaluate('window.rotateProbe=2')
            before=p.evaluate('s.pack[0].hp')
            for size in (SMALL,WIDE):
                p.set_viewport_size(size)
                for platform in ('web','ya'):
                    p.evaluate('(v)=>document.documentElement.dataset.platform=v',platform)
                    assert p.evaluate("""()=>{
                      const box=id=>$(id).getBoundingClientRect();
                      const a=box('stick'),b=box('combat_strike'),ad=parseFloat(getComputedStyle(document.body).getPropertyValue('--ad'));
                      return box('play').right<innerWidth/2&&window.rotateProbe===2&&a.left>=7&&b.right<=innerWidth-7&&a.right<b.left&&
                        a.bottom<innerHeight-ad&&b.bottom<innerHeight-ad&&b.width>=44&&
                        $('combat_strike').contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
                    }"""), (size,platform)
            p.tap('#combat_strike')
            p.wait_for_function('(hp)=>s.pack[0].hp<hp',arg=before)
            p.set_viewport_size(PORTRAIT)
            assert p.evaluate('window.rotateProbe')==2
            assert not errors,errors
        finally:br.close();http.shutdown();http.server_close()
    print('Orientation: live drag, panel and actual battle survive rotation; touch targets clear the Yandex banner')

if __name__=='__main__':run()
