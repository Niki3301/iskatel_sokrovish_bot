"""Mobile game: actual interrupt and matching parry in different orientations."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
from time import time
import night

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'patrol65.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            p=br.new_page(viewport={'width':390,'height':750},has_touch=True,is_mobile=True)
            errors=[];p.set_default_timeout(10000);p.on('pageerror',lambda e: errors.append(str(e)))
            p.on('console', lambda m: print(m.type,m.text,flush=True) if m.type=='error' else None)
            p.goto(f'http://127.0.0.1:{http.server_port}')
            p.wait_for_function('()=>started')
            def seed(breed):
                with server.db() as c:
                    s=server.migrate(json.loads(c.execute('SELECT state FROM players').fetchone()[0]))
                    s.update(x=-4,y=-2,sx=0,sy=0,first_night='flee',energy=100,wild_at=time()+100,field_focus=0)
                    s['timers'].clear()
                    m=s['pack'][0]
                    m.update(x=-5,y=-2,hp=200,max=200,breed=breed,elite=False,turn=0,stun=0)
                    night.prepare(s,m,time()+10)
                    s['pack']=[m]
                    c.execute('UPDATE players SET state=?',(json.dumps(s),))
                p.reload()
                p.wait_for_function('()=>started')
                assert p.evaluate('()=>s.x===-4 && nearestWild()?.mode==="warn"'), (
                    p.evaluate('()=>({x:s.x,y:s.y,pack:s.pack.slice(0,2),started})'), errors)
            seed(7)
            p.get_by_text('Вой стаи · сбей ударом',exact=True).wait_for()
            p.tap('#combat_strike')
            p.wait_for_function('()=>s.wild_hit?.read==="interrupt" && !busy')
            seed(2)
            p.evaluate("()=>{document.querySelector('#quality').value='low';document.querySelector('#quality').dispatchEvent(new Event('change'))}")
            p.set_viewport_size({'width':568,'height':320})
            p.get_by_text('Паутина · поставь блок',exact=True).wait_for()
            p.tap('#combat_block')
            p.wait_for_function('()=>s.wild_hit?.read==="block" && s.energy===98 && !busy')
            assert not errors,errors
            print('Ordinary mobile combat: rally interrupted; block rewarded in small landscape low-quality viewport')
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
