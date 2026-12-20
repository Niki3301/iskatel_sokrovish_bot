"""Verify the painted attack in the real renderer and a normal mobile hunt."""
import json, os, time
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
import server, storage
from smoke import start

def run():
    assert not storage.URL
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'painted-combat.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion='no-preference')
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script("""(()=>{
          localStorage.setItem('purr.characters','painted');
          localStorage.setItem('purr.quality','low');
          const draw=CanvasRenderingContext2D.prototype.drawImage;
          window.attackDraws=[];
          CanvasRenderingContext2D.prototype.drawImage=function(img,...a){
            if(this.canvas.id==='world'&&img?.src?.endsWith('/fox-and-ember/fitil.png')&&a[1]>=176&&a[1]<352)window.attackDraws.push([a[0],a[1]]);
            return draw.call(this,img,...a)
          }
        })()""")
        p.goto(f'http://127.0.0.1:{http.server_port}')
        p.get_by_text('Рисованный пак · тест',exact=True).wait_for(timeout=20000)
        assert p.evaluate("""()=>{
          const c=document.createElement('canvas');c.width=c.height=160;
          const g=c.getContext('2d');g.translate(80,130);
          const paint=(dir,mode,time)=>{
            g.clearRect(-80,-130,160,160);
            if(!characterPack.draw(g,'hero',dir,mode,time,54))throw Error('missing sprite');
            return c.toDataURL();
          };
          const before=JSON.stringify(s);
          for(const d of [1,-1]){
            const frames=[0,80,160,240].map(t=>paint(d,'attack',t));
            if(new Set(frames).size!==4||frames.includes(paint(d,'idle',0)))return false;
            for(const [mode,first,second] of [['guard',0,100],['dodge',0,240]]){
              if(!characterPack.hasMotion('hero',d,mode)||paint(d,mode,first)===paint(d,mode,second))return false;
            }
          }
          return before===JSON.stringify(s);
        }""")
        # Set up a repeatable encounter in the isolated save, then attack using the normal game button.
        with server.db() as conn:
            state=json.loads(conn.execute('SELECT state FROM players').fetchone()[0])
            state.update(x=-4,y=-2,first_night='flee',wild_at=time.time()+180,field_focus=100,skills=['claw'])
            state['village']['choices']['cradle']=0
            state['pack'][0].update(hp=200,max=200)
            conn.execute('UPDATE players SET state=?',(json.dumps(state),))
        p.reload()
        p.wait_for_function("()=>s?.instinct?.charge===100&&started")
        p.get_by_text('Рисованный пак · тест',exact=True).wait_for(timeout=20000)
        before=p.evaluate('s.pack[0].hp')
        p.set_viewport_size({'width':690,'height':360})
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        p.tap('#combat_strike')
        try:
            p.wait_for_function('(hp)=>s.pack[0].hp<hp',arg=before,timeout=6000)
            p.wait_for_function('()=>new Set(attackDraws.map(x=>x[0])).size>=2',timeout=8000)
        except Exception:
            print(p.evaluate('()=>({pos:[s.x,s.y],enemies:s.pack.map(m=>[m.id,m.x,m.y,m.hp]),hp:s.hp,effect:impact?.kind,reduced,attackAt,clock,form:usingForm(),attackDraws,msg:$("msg").textContent})'),flush=True)
            raise
        p.set_viewport_size({'width':390,'height':750})
        assert p.evaluate('(hp)=>s.pack[0].hp<hp',before)
        assert not errors,errors
        print('Four distinct attack frames per direction; normal mobile battle draws the painted attack; landscape fits.')
        br.close();http.shutdown()

if __name__=='__main__':run()
