"""Fresh mobile preview, real roam snapshots, path to Liska and remote walk."""
from smoke import sync_playwright, server, storage, tempfile, os, Path
from review_age110 import Preview18Handler
from threading import Thread

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'motion.db'
        host=server.ThreadingHTTPServer(('127.0.0.1',0),Preview18Handler)
        Thread(target=host.serve_forever,daemon=True).start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        url=f'http://127.0.0.1:{host.server_port}'
        errors=[]
        try:
            def boot():
                p=br.new_page(viewport=dict(width=390,height=750),is_mobile=True,has_touch=True,reduced_motion='no-preference')
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.goto(url)
                p.get_by_role('button',name='Мне есть 18, войти').tap()
                p.wait_for_function('()=>started&&!!s&&!busy')
                return p
            a=boot()
            a.wait_for_function("()=>[...stride.values()].some(p=>readMotion160(p,performance.now()).moving)",timeout=28000)
            evidence=a.evaluate("""()=>{
              const [id,track]=Array.from(stride.entries()).find(([_,v])=>readMotion160(v,performance.now()).moving);
              const m=s.pack.find(q=>q.id===id);
              const one=beastPosition(m,track,track.at+track.duration*.25),two=beastPosition(m,track,track.at+track.duration*.75);
              const d=Math.hypot(two.x-one.x,two.y-one.y);
              const mouth=beastPosition(m,track,track.at+track.duration);
              return {d,phaseOne:one.phase,phaseTwo:two.phase,endpoint:mouth.x===m.x&&mouth.y===m.y,tile:[m.x,m.y]};
            }""")
            assert evidence['d']>.10 and evidence['endpoint'] and evidence['phaseOne']!=evidence['phaseTwo'],evidence
            a.locator('#pathsOpen79').tap()
            a.locator('#path79 [data-path79="story"]').tap()
            a.wait_for_function('()=>s.x===2&&s.y===1&&!target&&s.quest==="new"',timeout=35000)
            a.locator('#dialogue').wait_for()
            a.set_viewport_size(dict(width=690,height=360))
            assert a.evaluate("points.some(p=>p.o.npc&&p.name==='Лиска')&&document.documentElement.scrollWidth<=innerWidth")
            b=boot()
            a.wait_for_function("()=>Array.from(remotePlayers.values()).some(p=>p.x===0&&p.y===0)",timeout=15000)
            b.locator('#pathsOpen79').tap()
            b.locator('#path79 [data-path79="story"]').tap()
            a.wait_for_function("()=>Array.from(remotePlayers.values()).some(p=>p.motion&&readMotion160(p.motion,performance.now()).moving)",timeout=15000)
            remote=a.evaluate("""()=>{
              const p=Array.from(remotePlayers.values()).find(p=>p.motion&&readMotion160(p.motion,performance.now()).moving);
              const z=remoteObject160(p,p.motion.at+p.motion.duration*.5);
              return {direction:z.dir,distance:Math.hypot(z.x-p.motion.x,z.y-p.motion.y),phase:z.gait.phase};
            }""")
            assert remote['distance']>.05 and 0<=remote['phase']<1,remote
            b.wait_for_function('()=>s.x===2&&s.y===1&&!target',timeout=20000)
            assert not errors,errors
            print(f'Fresh preview roam: sampled displacement {evidence["d"]:.3f} tile, exact authoritative end tile; Liska reachable after rotation; second player interpolates and walks, phase {remote["phase"]:.3f}.')
        finally:br.close();host.shutdown();host.server_close()

if __name__=='__main__':run()
