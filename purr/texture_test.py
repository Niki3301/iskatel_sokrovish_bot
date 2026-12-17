"""Simulate failed fetches, a bad WebP, restoration, and rapid camera changes."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'texture.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=755),device_scale_factor=2,is_mobile=True,has_touch=True)
        errors=[];blocked=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(12000)
        def fail(route):
            blocked.append(route.request.url)
            route.abort()
        for key in ('scenery','hd_hero','hd_motion_c','understory'):
            p.route('**/ember/'+key+'.webp',fail,times=1)
        p.route('**/ember/hd_coast.webp',lambda r:r.fulfill(content_type='image/webp',body=b'bad'),times=1)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_function("""()=>s&&sheet('understory')&&sheet('scenery')&&hdAsset('hero')&&hdAsset('motion_c')&&hdAsset('coast')""")
        assert len(blocked)==4
        assert p.evaluate("""()=>{
          const img=sheet("understory");
          return img.naturalWidth===512&&img.naturalHeight===512&&zones.every(z=>groundSets[z].every(i=>i>=0&&i<4))&&pawLine.length===16
        }""")
        assert p.evaluate("""()=>{
          const loaded=hdImages.get('hero');
          c.dispatchEvent(new Event('contextlost'));
          if(!renderLost)return false;
          c.dispatchEvent(new Event('contextrestored'));
          if(renderLost||terrainRegion||chunks56.size)return false;
          loaded.dispatchEvent(new Event('contextrestored'));
          return !hdImages.has('hero')
        }""")
        p.wait_for_function("()=>hdAsset('hero')&&terrainRegion===s.region")
        p.evaluate("""()=>{
          for(const q of ['low','high','auto']){
            $('quality').value=q;$('quality').onchange({target:$('quality')});
            for(const wide of [true,false]){
              zoomed=wide;paint();
              if(g.getImageData(c.width/2,c.height/2,1,1).data[3]<250)throw Error('blank frame')
            }
          }
          zoomed=true;paint()
        }""")
        # Move the camera across the shore repeatedly. The backing store must
        # stay bounded and stable when crossing a previous tile boundary.
        assert p.evaluate("""()=>{
          const orig=[s.x,s.y],seen=new Set();
          const saved=visual;
          visual={...saved};
          for(const [x,y] of [[36,0],[0,36],[-36,0],[0,-36],[33,-3],[0,0],[36,0]]){
            s.x=visual.x=x;s.y=visual.y=y;
            paint();paint();paint();
            seen.add(chunks56.size);
            if(chunks56.size>24||!terrainRegion||g.getImageData(c.width/2,c.height/2,1,1).data[3]<250)return false
          }
          [s.x,s.y]=orig;visual=saved;
          const previous=target;
          target={x:36,y:0};
          const path=routeSteps().slice();
          for(const [x,y] of path){
            if(solid(s.region,x,y)||Math.abs(x-s.x)+Math.abs(y-s.y)!==1)return false;
            s.x=x;s.y=y;routeSteps()
          }
          const complete=s.x===36&&s.y===0&&!routeSteps().length;
          [s.x,s.y]=orig;target=previous;paint();
          return complete&&seen.size>1
        }""")
        assert not errors,errors
        print('Network errors, decode retry, restoration and quality switches OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
