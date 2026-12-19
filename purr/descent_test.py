"""Touch client: stairs, telegraph, persistent boss and companion interaction."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
import depths, hearth, time

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'descent.db'
        http=start()
        try:
            br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
            p=br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True)
            p.set_default_timeout(12000)
            errors=[]
            p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(http.server_port))
            p.wait_for_function('()=>s?.camp&&started')
            # The first visit shows the authored route before the first move.
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);x,y=hearth.site('cradle')
                s.update(x=x,y=y,hp=100,first_night='flee',wild_at=time.time()+180)
                s['village']['choices']['cradle']=0
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>s?.depth&&started')
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Тайна',exact=True).tap()
            p.get_by_text('Северный обход',exact=False).wait_for()
            assert p.get_by_role('button',name='Восток',exact=True).is_disabled()
            p.get_by_role('button',name='Юг',exact=True).tap()
            p.wait_for_function('()=>s?.depth?.pos[1]===2')
            p.tap('#huntClose')
            road,_=depths.layout('cradle',0)
            winch=next(iter(depths.landmarks('cradle',0)))
            winch_dir,winch_pos=next((i,[winch[0]-dx,winch[1]-dy]) for i,(dx,dy) in enumerate(depths.DIRECTIONS)
                                      if (winch[0]-dx,winch[1]-dy) in road)
            direction,position=next((i,[15-dx,15-dy]) for i,(dx,dy) in enumerate(depths.DIRECTIONS) if (15-dx,15-dy) in road)
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);x,y=hearth.site('cradle')
                s.update(x=x,y=y,hp=100,first_night='flee',depth_focus=75,skills=['lord'],wild_at=time.time()+180)
                s['village']['choices']['cradle']=0
                s['village']['maps']={'cradle':dict(level=0,pos=winch_pos,revision=0,used=[],route=1)}
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>s?.depth&&started')
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Тайна',exact=True).tap()
            p.get_by_role('button',name='Поднять ворот · '+('Восток','Юг','Запад','Север')[winch_dir],exact=True).tap()
            p.wait_for_function('()=>s?.depth?.goal?.done===1')
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);s['village']['maps']['cradle']['pos']=position
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>s?.depth?.goal?.done===1&&started')
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Тайна',exact=True).tap()
            p.get_by_role('button',name=('Восток','Юг','Запад','Север')[direction],exact=True).tap()
            p.get_by_role('heading',name='Шахтный страж',exact=False).wait_for()
            p.get_by_role('button',name='Удар',exact=True).tap()
            p.get_by_role('button',name='Блок и контратака',exact=True).wait_for()
            p.reload();p.wait_for_function('()=>s?.depth?.guardian?.warning&&started')
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Тайна',exact=True).tap()
            p.wait_for_timeout(210);p.get_by_role('button',name='Пробудить инстинкт',exact=True).tap()
            p.wait_for_function('()=>s?.depth?.guardian?.instinct?.turns===3')
            p.wait_for_timeout(210);p.get_by_role('button',name='Блок и контратака',exact=True).tap()
            p.wait_for_function('()=>s?.depth?.guardian&&!s.depth.guardian.warning&&s.hp===100')
            for _ in range(6):
                if p.evaluate('()=>s.depth.level===1'):break
                name='Блок и контратака' if p.evaluate('()=>s.depth.guardian.warning') else 'Удар'
                revision=p.evaluate('()=>s.depth.revision')
                p.wait_for_timeout(210);p.get_by_role('button',name=name,exact=True).tap()
                p.wait_for_function('(rev)=>s.depth.revision>rev',arg=revision)
            assert p.evaluate('()=>s.depth.level===1&&s.hp===100')
            p.tap('#huntClose')
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);d=s['village']['maps']['cradle']
                d['pos']=[15,15];d['guardian']=dict(hp=30,turn=1,variant=2,retreat=[14,15])
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function("()=>s?.depth?.guardian?.move==='current'&&started")
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Тайна',exact=True).tap()
            p.get_by_role('button',name='Уворот и удар',exact=True).tap()
            p.wait_for_function("()=>s?.depth?.guardian?.move==='open'&&s.depth.guardian.hp===22")
            p.tap('#huntClose')
            with server.db() as c:
                s=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);s.update(x=0,y=0)
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>s?.camp&&s.x===0&&s.y===0&&started')
            p.tap('#huntOpen');p.locator('#fieldNav').get_by_role('button',name='Пушок',exact=True).tap()
            p.get_by_role('button',name='Погладить · +2 дружбы',exact=True).tap()
            p.wait_for_function('()=>s.village.bond===2&&s.camp.companion.ready>0')
            assert p.get_by_role('button',name='Поиграть с огоньком · 3 энергии',exact=True).is_disabled()
            assert p.evaluate("()=>$('huntBook').scrollWidth<=$('huntBook').clientWidth+1")
            assert not errors,errors
            br.close()
        finally:http.shutdown();http.server_close()
    print('Touch: persisted mine objective, guardian at stairs, telegraph, block, reload, instinct, floor, river dodge, companion cooldown OK')

if __name__=='__main__':run()
