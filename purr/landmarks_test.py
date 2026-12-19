"""Portable regional motifs can be found and reached in the real client."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'landmarks.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            p=br.new_page(viewport=dict(width=844,height=390),has_touch=True,is_mobile=True,reduced_motion='reduce')
            p.set_default_timeout(22000)
            errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(http.server_port))
            p.wait_for_function('()=>started&&s?.camp')
            with server.db() as conn:
                s=json.loads(conn.execute('SELECT state FROM players').fetchone()[0]);s.update(x=0,y=0,first_night='flee',wild_at=time.time()+180)
                conn.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function("()=>started&&s.first_night==='flee'")
            assert p.evaluate("""()=>{
              const paper=document.createElement('canvas'),out=new Set(),names=new Set();
              paper.width=1100;paper.height=1200;
              const brush=paper.getContext('2d');
              for(const zone of zones){
                const m=site61(zone);
                if(!m||solid(zone,m.x,m.y))return false;
                names.add(m.name);brush.clearRect(0,0,paper.width,paper.height);
                landmark61(brush,zone);
                const [x,y]=iso(m.x+.2,m.y-.15);
                const rgba=brush.getImageData(Math.floor(x)-45,Math.floor(y)-76,91,92).data;
                let visible=0,hash=1;
                for(let i=3;i<rgba.length;i+=4){if(rgba[i]){visible++;hash=Math.imul(hash,31)+i|0}}
                if(visible<250)return false;
                out.add(hash);
              }
              return names.size===12&&out.size===12;
            }""")
            p.tap('#huntOpen')
            p.get_by_role('button',name='Тропы региона',exact=False).tap()
            p.get_by_role('button',name='Ориентир: Мятные ворота · проложить путь',exact=True).tap()
            p.wait_for_function("()=>{const m=site61('cradle');return s.x===m.x&&s.y===m.y}")
            if os.getenv('CAPTURE_SITE'):
                p.evaluate("()=>{fieldTarget=null;if($('huntBook').open)$('huntBook').close()}")
                p.screenshot(path=os.environ['CAPTURE_SITE'])
            assert not errors,errors
        finally:br.close();http.shutdown();http.server_close()
    print('Landmarks: 12 distinct silhouettes, all on reachable terrain; live phone route reaches Mint Gate')

if __name__=='__main__':run()
