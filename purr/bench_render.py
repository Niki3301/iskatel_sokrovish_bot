"""Measure fixed camera samples and transferred asset bytes in standalone Chromium."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

assert not storage.URL
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 server.DB=Path(tmp)/'bench.db'
 http=start()
 br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 for w,h,dpr in ((390,755,2),(1366,768,1)):
    p=br.new_page(viewport=dict(width=w,height=h),device_scale_factor=dpr)
    p.goto('http://127.0.0.1:'+str(http.server_port))
    p.wait_for_function('()=>s&&hdImages.get("hero")&&terrain')
    p.wait_for_timeout(1700)
    print(w,'cold',p.evaluate('performance.getEntriesByType("resource").reduce((n,r)=>n+r.transferSize,0)'))
    for mode in ('camp','house','map'):
        p.evaluate("""mode=>{zoomed=mode!=='map';s.x=visual.x=mode==='camp'?0:36;s.y=visual.y=0;paint()}""",mode)
        p.wait_for_timeout(600)
        print(mode,p.evaluate("""()=>{const times=[];
          for(let n=0;n<42;n++){
            clock+=16.67;
            const t=performance.now();paint();g.getImageData(c.width/2,c.height/2,1,1);
            if(n>=6)times.push(performance.now()-t)
          }
          times.sort((a,b)=>a-b);
          return [Math.round(times[18]*10)/10,Math.round(times[34]*10)/10,c.width,c.height,chunks56.size,terrain.width*terrain.height*4]
        }"""),flush=True)
    p.close()
 br.close();http.shutdown()
