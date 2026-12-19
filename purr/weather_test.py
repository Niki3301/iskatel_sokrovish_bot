"""Visual regression for regional weather, magic and the camp familiar."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'weather.db'
        http=start()
        try:
            br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
            page=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True)
            page.set_default_timeout(18000)
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto('http://127.0.0.1:'+str(http.server_port))
            page.wait_for_function('()=>s?.camp&&started')
            with server.db() as conn:
                s=json.loads(conn.execute('SELECT state FROM players').fetchone()[0]);s.update(x=0,y=0,first_night='flee',wild_at=time.time()+180)
                s['village']['choices']['cradle']=0;s['stock']['cradle']=3
                conn.execute('UPDATE players SET state=?',(json.dumps(s),))
            page.reload();page.wait_for_function("()=>s?.stock?.cradle===3&&started")
            assert page.evaluate('''()=>{
              const looks=zones.map(palette61);
              if(new Set(looks.map(x=>x[3])).size!==12||new Set(looks.map(x=>x[2])).size!==12)return false;
              const n=worldLook60('cradle',0), day=worldLook60('cradle',720), mild=worldLook60('cradle',167), rain=worldLook60('cradle',230);
              return n.night>day.night&&mild.strength>0&&mild.strength<rain.strength&&rain.strength===1&&
                worldLook60('ice',230).kind==='snow'&&worldLook60('ash',230).kind==='ash'&&worldLook60('ruins',230).kind==='mist';
            }''')
            assert page.evaluate("async()=>{const ok=await act({kind:'rune',element:'ice'});return ok&&magic60.element==='ice'&&s.stock.cradle===2}")
            page.wait_for_function("()=>lightSheets.has('lamp60-ice')")
            page.evaluate("()=>{wearLight(fluff);petIdle60=clock}")
            page.wait_for_function("()=>lightChoice('pet')===fluff&&restPet60(fluff)>.9")
            assert page.evaluate("()=>{petJoy=performance.now()+800;return restPet60(fluff)===0}")
            assert page.evaluate('''()=>{
              const loc={...camera},was={x:s.x,y:s.y};
              camera={x:850,y:300,k:.6};s.x=40;s.y=-40;
              try{
                // Invoke the same masked sea layer used by the game. It must paint a nonempty scene away from land.
                g.save();g.setTransform(.6,0,0,.6,c.width/2-510,c.height/2-180);sea56();g.restore();
                return g.getImageData(c.width/2,c.height/2,1,1).data[3]>0;
              }finally{camera=loc;s.x=was.x;s.y=was.y}
            }''')
            if os.getenv('CAPTURE60'):
                page.screenshot(path=os.environ['CAPTURE60'])
            with server.db() as conn:
                s=json.loads(conn.execute('SELECT state FROM players').fetchone()[0]);s.update(x=-4,y=-2,field_focus=100,skills=['claw'])
                s['pack'][0].update(hp=200,max=200)
                conn.execute('UPDATE players SET state=?',(json.dumps(s),))
            page.reload();page.wait_for_function("()=>s?.instinct?.charge===100&&started")
            page.get_by_role('button',name='Пробудить инстинкт',exact=True).tap()
            page.wait_for_function('()=>s.instinct.left===3')
            page.wait_for_timeout(470)
            page.tap('#combat_strike')
            page.wait_for_function('()=>s.instinct.left===2')
            assert not errors,errors
            br.close()
        finally:http.shutdown();http.server_close()
    print('Touch: gradual regional weather, live ice rune light, companion rest, sea layer and wildlife Instinct OK')

if __name__=='__main__':run()
