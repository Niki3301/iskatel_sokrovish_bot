"""Reproducible Chromium timing, input cadence and cache checks."""
from smoke import start,server,storage
from playwright.sync_api import sync_playwright
import tempfile,os
from pathlib import Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'perf.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':1366,'height':768})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+str(http.server_port))
        page.wait_for_selector('#route button')
        print('Paint benchmark in ms per frame',page.evaluate("""()=>{
          const times=[];
          for(let n=0;n<100;n++){
            clock+=16.67;
            const t=performance.now();paint();g.getImageData(c.width/2,c.height/2,1,1);
            if(n>=10)times.push(performance.now()-t)
          }
          times.sort((a,b)=>a-b);
          return [times[45],times[85],c.width,c.height]
        }"""),flush=True)
        page.evaluate("""()=>{
          window.land=terrain; window.repaintCount=0;const make=makeTiles;
          makeTiles=function(...args){repaintCount++;return make(...args)};
          window.steps=[];window.timings=[];const old=paint;
          paint=function(){old();timings.push(performance.now())};
          const send=request;request=function(p,args){
            if(p==='/act'&&JSON.parse(args.body).kind==='move')steps.push(performance.now());
            return send(p,args);
          }
        }""")
        page.keyboard.down('d')
        for _ in range(20):
            page.keyboard.down('d')
            page.wait_for_timeout(48)
        page.keyboard.up('d')
        page.wait_for_function('()=>!driving&&!busy',timeout=3000)
        page.wait_for_timeout(540)
        print('Step times and position',page.evaluate('[steps.map(x=>Math.round(x-steps[0])),s.x,visual.x,!!walk]'))
        print('Paint calls',page.evaluate('timings.length'))
        print('Errors',errors)
        assert page.evaluate('steps.length>=2&&steps.every((v,i)=>!i||v-steps[i-1]>=350)&&visual.x>0&&Math.abs(visual.x+visual.y)<.01&&Math.hypot(visual.x,visual.y)<=steps.length+.001&&visual.x===exactX(s)&&visual.y===exactY(s)&&!walk')
        assert page.evaluate('land===terrain&&repaintCount===0')
        assert not errors
        br.close();http.shutdown()

if __name__=='__main__':run()
