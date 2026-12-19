"""Touch client: chapter navigation, clues, decision and save reload."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import time


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'witness.db'
        http=start()
        try:
            br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
            p=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True)
            p.set_default_timeout(35000)
            errors=[]
            p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(http.server_port))
            p.wait_for_function('()=>s?.witness&&started')
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);s.update(first_night='flee',wild_at=time.time()+180)
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function("()=>s?.witness&&!s.witness.open&&s.first_night==='flee'&&started")
            def open_story():
                p.tap('#huntOpen')
                p.locator('#fieldNav').get_by_role('button',name='Сюжет',exact=True).tap()
            open_story()
            p.get_by_text('Раскрой тайну Зелёной колыбели',exact=False).wait_for()
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);s.update(first_night='flee',wild_at=time.time()+180)
                s['village']['choices']['cradle']=0
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>s?.witness?.open&&started')
            open_story();p.get_by_role('button',name='Поговорить с Лиской',exact=True).tap()
            for i,label in enumerate(('Осмотреть корни','Поднять бубенчик'),1):
                p.get_by_role('button',name='К месту · '+label,exact=True).tap()
                p.get_by_role('button',name=label,exact=True).tap()
                p.wait_for_function('(i)=>s.witness.step===i+1',arg=i)
            p.get_by_role('button',name='К месту · Вернуться к костру',exact=True).tap()
            try:
                p.get_by_role('button',name='Повесить у костра · +2 доверия Лиски',exact=True).tap()
            except Exception:
                print(p.evaluate('()=>({x:s.x,y:s.y,target,fieldTarget,walk,step:s.witness.step,open:$("huntBook").open,msg:$("msg").textContent,body:$("huntBody").textContent.slice(0,800)})'),flush=True)
                raise
            p.get_by_text('Глава завершена',exact=True).wait_for()
            p.reload();p.wait_for_function('()=>s?.witness?.step===4&&started')
            open_story();p.locator('#huntBody').get_by_text('Вы вместе повесили бубенчик',exact=False).wait_for()
            p.locator('#huntBody [data-witness-face] canvas').wait_for()
            assert p.evaluate("()=>$('huntBook').scrollWidth<=$('huntBook').clientWidth+1&&s.ties['0']===2")
            assert not errors,errors
            br.close()
        finally:http.shutdown();http.server_close()
    print('Touch: locked chapter, clue routes, choice, reload and width OK')

if __name__=='__main__':run()
