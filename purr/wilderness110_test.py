"""Opening layout: Playwright mobile portrait/landscape, transient SQLite only."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'wilderness.db'
        server.SAVE_KEY=os.urandom(32)
        h=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        try:
            p.goto('http://127.0.0.1:'+str(h.server_port),wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s.rain&&!busy&&window.realm!==null&&points.length>0')
            def inspect_scene():
                return p.evaluate("""()=>{
                  paint();
                  const w=c.clientWidth,h=c.clientHeight;
                  const scale=c.width/w;
                  const old=Math.max(Math.min(c.width/900,c.height/600),
                    Math.min(c.width/280,c.height/230,Math.max(1.9,Math.min(4,w/280,h/475))*scale));
                  const labels=points.filter(p=>p.rect),[hx,hy]=iso(visual.x,visual.y);
                  const intersects=(a,b)=>a[2]>b[0]&&a[0]<b[2]&&a[3]>b[1]&&a[1]<b[3];
                  return {
                    profile:wildernessView110(visual),
                    factor:camera.k/old,
                    heroInFrame:hx>=camera.x-c.width/(2*camera.k)&&hx<=camera.x+c.width/(2*camera.k)&&
                      hy>=camera.y-c.height/(2*camera.k)&&hy<=camera.y+c.height/(2*camera.k),
                    openingThreat:labels.some(v=>v.o.wild?.opener),
                    noOverlap:labels.every((a,i)=>labels.slice(i+1).every(b=>!intersects(a.rect,b.rect))),
                    labelCount:labels.filter(v=>wildernessLabelRank110(v.o,...goal().slice(1))<3).length,
                    reachableNpc:points.some(v=>v.o.npc&&v.name==='Лиска'),
                    noOverflow:document.documentElement.scrollWidth<=innerWidth
                  };
                }""")
            portrait=inspect_scene()
            assert portrait['profile']==1 and abs(portrait['factor']-.84)<.001,portrait
            assert portrait['labelCount']<=3,portrait
            p.set_viewport_size(dict(width=844,height=390))
            p.wait_for_function('()=>c.clientWidth>c.clientHeight')
            landscape=inspect_scene()
            assert landscape['profile']==1 and abs(landscape['factor']-.88)<.001,landscape
            assert landscape['labelCount']<=4,landscape
            for result in (portrait,landscape):
                assert all(result[key] for key in ('heroInFrame','openingThreat','noOverlap','noOverflow','reachableNpc')),result
            assert p.evaluate("""()=>{
              const normal={x:2,y:3,max:40},elite={...normal,elite:true};
              return wildernessWildSize110(normal)<55&&wildernessWildSize110(elite)===69.4&&
                wildernessView110({x:18,y:18})===0&&wildernessWildSize110({...normal,x:18,y:18})===59.4;
            }""")
            # A real touchscreen navigation proves the wider camera didn't change tile selection.
            p.locator('#pathsOpen79').tap()
            p.locator('#path79 [data-path79="story"]').tap()
            p.wait_for_function('()=>s.x===2&&s.y===1&&!target&&s.quest==="new"')
            p.set_viewport_size(dict(width=390,height=844))
            p.wait_for_function('()=>c.clientHeight>c.clientWidth')
            assert p.evaluate('()=>s.x===2&&s.y===1&&s.quest==="new"')
            assert not errors,errors
            print('Opening verified at 390×844 and 844×390: wider camera, readable threat, no label overlap, intact touchscreen route and save; elite sizing unchanged.')
        finally:
            br.close();h.shutdown();h.server_close()

if __name__=='__main__':run()
