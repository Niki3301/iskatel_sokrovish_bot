"""One real mobile dispatch through UI; deterministic animal clock in an isolated profile."""
import json,time
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'dispatch140.db'
        host=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        u='http://127.0.0.1:'+str(host.server_port)
        try:
            def phase(v):
                p.wait_for_function("(v)=>s.dispatch140.active?.phase===v&&!busy",arg=v,timeout=40000)
            def walk(x,y):
                p.wait_for_function("([x,y])=>s.x===x&&s.y===y&&!target&&!busy",arg=[x,y],timeout=62000)
            def panel():
                p.locator('#dispatch140Open').tap()
                p.locator('#dispatch140').wait_for()
            p.goto(u);p.wait_for_function('()=>started&&!!s.dispatch140')
            p.locator('#route button').first.tap();walk(2,1)
            panel();p.get_by_role('button',name='Тихий след',exact=True).tap();phase('hunt')
            p.locator('#dispatch140').get_by_role('button',name='Закрыть',exact=True).tap()
            with server.db() as c:
                d=json.loads(c.execute('SELECT state FROM players').fetchone()[0]);d['wild_at']=time.time()+900
                c.execute('UPDATE players SET state=?',(json.dumps(d),))
            p.reload();p.wait_for_function('()=>started&&!!s.dispatch140')
            panel();p.get_by_role('button',name='Идти пешком',exact=True).tap();walk(0,17)
            m=p.evaluate("()=>s.pack.find(m=>m.name.includes('Крысолов')&&m.hp>0)")
            assert m,p.evaluate("()=>s.pack.map(m=>m.name)")
            p.evaluate("([x,y])=>navigateTo(x,y)",[m['x'],m['y']]);walk(m['x'],m['y'])
            for n in range(12):
                if p.evaluate("()=>s.dispatch140.active.phase!=='hunt'"):break
                assert p.evaluate("""async(id)=>{
                   const a=s.pack.find(item=>item.id===id);
                   await act({kind:a.hp*2<=a.max?'wild_spare':'wild_assist',foe:a.id,turn:a.turn});
                   return a.hp>0
                }""",m['id'])
                p.wait_for_timeout(500)
            phase('chapel')
            p.reload();p.wait_for_function('()=>started&&!!s.dispatch140');phase('chapel')
            panel();p.get_by_role('button',name='Идти пешком',exact=True).tap();phase('sentry')
            p.wait_for_function('()=>!target&&!busy')
            panel();p.get_by_role('button',name='Идти пешком',exact=True).tap();walk(15,12)
            panel();p.get_by_role('button',name='К дозорному',exact=True).tap()
            p.locator('#rain76').get_by_role('button',name='Сразиться: Жестяной дозорный',exact=True).tap()
            p.wait_for_function("()=>s.rain.run?.foe==='scout'")
            for _ in range(22):
                x=p.evaluate('s.rain.run')
                if x['result']:break
                f=x['forecast'];lane=x['lane']
                if lane not in f['tiles']:move='counter' if x['charge'] else 'strike'
                elif x['hero']>f['damage'] and (x['hp']<=7 or x['charge'] and x['hp']<=14):move='counter' if x['charge'] else 'strike'
                elif f['pattern']=='wide':move='guard'
                elif lane>0 and lane-1 not in f['tiles']:move='left'
                elif lane<2 and lane+1 not in f['tiles']:move='right'
                else:move='guard'
                p.locator(f'#rain76 [data-rain-key="{move}"]').tap()
                p.wait_for_function('(rev)=>!busy&&s.rain.run?.rev>rev',arg=x['rev'])
            phase('deliver')
            p.locator('#rain76').get_by_role('button',name='Вернуться в город',exact=True).tap()
            p.locator('#rain76').get_by_role('button',name='Закрыть',exact=True).tap()
            panel();p.get_by_role('button',name='Идти пешком',exact=True).tap();walk(25,22)
            p.set_viewport_size({'width':690,'height':360})
            panel();before=p.evaluate('()=>[s.coins,s.xp,s.quest]')
            p.get_by_role('button',name='Сдать груз Золе',exact=True).tap()
            p.wait_for_function('()=>s.dispatch140.last?.paid&&!s.dispatch140.active&&!busy')
            assert p.evaluate('()=>[s.coins,s.xp,s.quest]')==[before[0]+8,before[1]+10,before[2]]
            portrait=p.locator('#dispatch140 .dispatchPortrait140[data-mood="glad"]')
            portrait.wait_for()
            assert p.locator('#dispatch140').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            if shot:=os.environ.get('PURR140_SHOT'):p.screenshot(path=shot)
            assert not errors,errors
            print('Fresh mobile: accepted with Liska, walked the four phases, completed real wild/city combat, saved on reload, and received exactly +8 coins/+10 XP with Zola portrait; landscape fit.')
        finally:
            br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
