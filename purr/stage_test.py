"""Live atlas, combat and dialogue regression. Optional capture via CAPTURE53."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path
import base64

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'stage.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=2)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.wait_for_function("()=>hdAsset('cast')&&hdAsset('hero')&&hdAsset('motion_c')")
        out=os.getenv('CAPTURE53')
        if out:
            cli=p.context.new_cdp_session(p)
            frames=[]
            def snap(e):
                cli.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
                frames.append((e['metadata']['timestamp'],e['data']))
            cli.on('Page.screencastFrame',snap)
            cli.send('Page.startScreencast',dict(format='jpeg',quality=91,maxWidth=780,maxHeight=1520))
            p.screenshot(path=out+'/PURR-0.53.png')
        p.wait_for_timeout(480)
        p.tap('#combat_block')
        p.wait_for_function('()=>s.wild_hit?.apparition===1&&!busy')
        p.wait_for_timeout(510)
        p.tap('#combat_strike')
        p.wait_for_function('()=>performance.now()>=combatReady&&!busy')
        p.wait_for_timeout(320)
        p.tap('#combat_spare')
        p.wait_for_timeout(620)
        p.tap('#route button')
        p.wait_for_selector('#dialogue canvas')
        p.wait_for_timeout(670)
        if out:p.screenshot(path=out+'/PURR-Liska.png')
        p.tap('#dialogue div button')
        p.wait_for_timeout(1200)
        if out:
            cli.send('Page.stopScreencast')
            with open(out+'/frames.txt','w') as f:
                for i,(t,data) in enumerate(frames[:-1]):
                    Path(out+'/f%d.jpg'%i).write_bytes(base64.b64decode(data))
                    print("file 'f%d.jpg'\nduration %.4f"%(i,frames[i+1][0]-t),file=f)
        p.wait_for_function("()=>[...'abcd'].map(k=>hdAsset('motion_'+k)?.width===768).every(Boolean)")
        assert p.evaluate("""()=>{
          const ctx=document.createElement('canvas').getContext('2d');
          for(let id=0;id<24;id++){
            ctx.clearRect(0,0,100,100);ctx.save();ctx.translate(50,96);
            resident53(ctx,id,96);ctx.restore();
            if(!ctx.getImageData(0,0,100,100).data.some(x=>x))return false;
          }
          return document.querySelector('#life').getBoundingClientRect().width>0;
        }""")
        assert not errors,errors
        print('Cast, health, combat, portraits and motion sheets OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
