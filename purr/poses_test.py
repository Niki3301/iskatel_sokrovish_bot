"""Form selection, motion previews, atlas recovery, and combat pose dispatch."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'poses.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True)
        errors=[];blocked=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(10000)
        def fail(route):
            blocked.append(route.request.url)
            route.abort()
        p.route('**/ember/lynx57.webp',fail,times=1)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_function('()=>s?.archive?.growth')
        original=p.evaluate('s.archive.growth.active')
        p.tap('#powerUp')
        p.locator('#archive button').filter(has_text='Эволюция').first.tap()
        p.select_option('#branch55','0')
        p.select_option('#preview57','attack')
        p.wait_for_function("()=>sheets57.has('lynx57')")
        assert len(blocked)==1
        p.select_option('#branch55','10')
        p.wait_for_function("()=>sheets57.has('bastion57')")
        assert p.evaluate("s.archive.growth.active")==original
        assert p.evaluate("""()=>{
          const cv=document.createElement('canvas');cv.width=cv.height=128;
          const ctx=cv.getContext('2d');ctx.translate(64,115);
          const paint=(id,k,t)=>{
            ctx.clearRect(-64,-115,128,128);
            if(!formSprite(ctx,105,0,id,[k,t]))throw Error('missing form '+id);
            if(!ctx.getImageData(0,0,128,128).data.some((n,i)=>i%4===3&&n>170))throw Error('empty');
            return cv.toDataURL()
          };
          for(let i=0;i<15;i++){
            const stances=new Set(['idle','walk','run','guard','attack','dodge','hurt','fallen'].map(k=>paint(i,k,.58)));
            if(stances.size!==8)throw Error('missing stance '+i+' '+stances.size);
          }
          const old=[attackAt,guardAt,dodgeAt,hurtAt,s.hp];
          try{
            attackAt=clock-100;guardAt=dodgeAt=hurtAt=-5000;
            if(action57(13)[0]!=='attack')return false;
            hurtAt=clock-20;if(action57(2)[0]!=='hurt')return false;
            dodgeAt=clock-10;if(action57(0)[0]!=='dodge')return false;
            s.hp=0;if(action57(0)[0]!=='fallen')return false;
          }finally{[attackAt,guardAt,dodgeAt,hurtAt,s.hp]=old}
          return document.documentElement.scrollWidth<=innerWidth
        }""")
        assert not errors,errors
        print('15 forms x 8 stances, non-mutating preview, retry, combat priority OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
