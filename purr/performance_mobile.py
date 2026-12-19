"""Repeatable mobile measurements against the local game. No production requests."""
from pathlib import Path
from statistics import median
import json, os, tempfile, time
from smoke import sync_playwright, start, server, storage

TRACE = """async ()=>{
 const samples=[],gaps=[],costs={};let step=0,last;
 const old={groundPass,draw,weather,atmosphere};
 for(const [name,fn] of Object.entries(old)){
   const wrap=(...args)=>{const a=performance.now();try{return fn(...args)}finally{(costs[name]??=[]).push(performance.now()-a)}};
   if(name==='groundPass')groundPass=wrap;
   if(name==='draw')draw=wrap;
   if(name==='weather')weather=wrap;
   if(name==='atmosphere')atmosphere=wrap;
 }
 const getStats=a=>{const f=[...a].sort((a,b)=>a-b);return [f[Math.floor(f.length*.5)],f[Math.floor(f.length*.95)]]};
 try{
  return await new Promise(resolve=>{
    function tick(now){
      if(last)gaps.push(now-last);last=now;
      const t=performance.now();clock=now;paint();g.getImageData(c.width>>1,c.height>>1,1,1);
      samples.push(performance.now()-t);
      if(++step<65){requestAnimationFrame(tick);return}
      const surfaces=[c,terrain,groundCache,paper56,...[...chunks56.values()].map(tile=>tile.img),...lightSheets.values()];
      const pixels=surfaces.reduce((n,a)=>n+(a?a.width*a.height:0),0);
      resolve({paint_ms:getStats(samples.slice(5)),raf_ms:getStats(gaps.slice(5)),backing_mib:pixels*4/(1024**2),
        js_mib:performance.memory?.usedJSHeapSize/(1024**2)||null,
        calls:Object.fromEntries(Object.entries(costs).map(([k,v])=>[k,getStats(v)])),
        enemies:s.pack.filter(m=>m.mode==='warn'&&m.hp).length});
    }
    requestAnimationFrame(tick)
  })
 }finally{({groundPass,draw,weather,atmosphere}=old)}
}"""

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'perf.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        url=f'http://127.0.0.1:{http.server_port}'
        try:
            for quality in ('auto','low'):
                cold=[]
                for _ in range(3):
                    ctx=br.new_context(viewport={'width':390,'height':750},device_scale_factor=2,
                                       is_mobile=True,has_touch=True,reduced_motion='no-preference')
                    ctx.add_init_script(f"localStorage.setItem('purr.quality','{quality}');")
                    page=ctx.new_page()
                    page.route('https://telegram.org/**',lambda r:r.fulfill(status=200,body=''))
                    cdp=ctx.new_cdp_session(page)
                    cdp.send('Network.enable')
                    cdp.send('Network.emulateNetworkConditions',dict(offline=False,latency=90,
                        downloadThroughput=4*1024*1024,uploadThroughput=1024*1024))
                    page.goto(url,wait_until='commit')
                    page.wait_for_function("()=>typeof started!=='undefined' && started")
                    cold.append(page.evaluate('performance.now()'))
                    if len(cold)<3:ctx.close()
                print(quality,'cold ready ms, median + runs:',round(median(cold)),[round(v) for v in cold],flush=True)
                cdp.send('Network.emulateNetworkConditions',dict(offline=False,latency=0,downloadThroughput=-1,uploadThroughput=-1))
                page.wait_for_timeout(1400)
                # Retain exactly one render loop during sampling; pause the game's RAF
                # driver via its visibility gate, still call the real paint pipeline.
                page.evaluate('paused=true')
                print(quality,'quiet',json.dumps(page.evaluate(TRACE)),flush=True)
                # Keep the scene fixed while the full renderer draws actual warning sprites.
                page.evaluate("""()=>{
                  s.x=-4;s.y=-2;visual={x:-4,y:-2,dir:1};s.first_night='flee';
                  const base=s.pack[0];s.pack=Array.from({length:5},(_,i)=>({...base,id:'perf'+i,mode:'warn',
                    x:-4+[-1,0,1,1,0][i],y:-2+[0,1,0,1,-1][i],hp:24,max:24,pattern:'bite'}));
                  render();packMotionUntil=performance.now()+15000;paint()
                }""")
                page.wait_for_timeout(1050)
                assert page.is_visible('#combat_block')
                result=page.evaluate(TRACE)
                assert result['enemies']==5
                print(quality,'five warning mobs',json.dumps(result),flush=True)
                ctx.close()
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
