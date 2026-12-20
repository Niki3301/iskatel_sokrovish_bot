"""Four independent clients, reconnect, hidden picks and an unrated result."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'team.db'
        with server.db() as conn:
            for k,name in zip('abcd',('Мох','Дым','Пух','Искра')):
                state=server.migrate(dict(server.fresh(),region='cradle',x=0,y=0,name=name,
                                     weapon='Лунный коготь' if k=='a' else None))
                conn.execute('INSERT INTO players VALUES (?,?)',(k,json.dumps(state)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        people=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320),(390,750),(568,320))]
        a,b,c,d=people;errors=[]
        try:
            def boot(p):
                p.goto(url);p.wait_for_function('()=>started&&!!team88')
            def modal(p):
                p.locator('[data-tab=team]').tap()
                p.locator('#teamOpen88').tap()
                p.locator('#team88').wait_for()
            def tap(p,label):
                p.wait_for_function('()=>!busy&&!teamBusy88&&!paused')
                p.locator('#team88').get_by_role('button',name=label,exact=True).click()
            def wait(p,cond):
                p.wait_for_function('()=>started&&!!team88&&!busy&&!teamBusy88&&('+cond+')',timeout=20000)
            for p,k in zip(people,'abcd'):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
            for p in (a,b,c):
                tap(p,'Встать в очередь 2×2');wait(p,'team88.ticket&&!team88.match')
            tap(d,'Встать в очередь 2×2')
            for i,p in enumerate(people):
                wait(p,f'team88.match?.phase==="choose"&&team88.match.you==={i}')
                assert p.evaluate('()=>team88.match.members.every(x=>x.hp===28)')
            for p,label in zip(people,['Страж','Нападающий','Нападающий','Нападающий']):tap(p,label)
            for p in people:wait(p,'team88.match?.phase==="battle"')
            tap(a,'Прикрыть напарника');wait(a,'team88.match.mine?.[0]==="cover"')
            wait(b,'team88.match.members[0].ready&&team88.match.mine===null')
            assert b.evaluate("()=>!('picks' in team88.match)")
            tap(b,'Удар: Искра');wait(b,'team88.match.mine?.[1]===3')
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            a.set_viewport_size(dict(width=568,height=320));a.reload()
            wait(a,'team88.match.mine?.[0]==="cover"&&team88.match.members[1].ready');modal(a)
            tap(c,'Удар: Дым');tap(d,'Удар: Дым')
            for p in people:wait(p,'team88.match.turn===1&&team88.match.members[1].hp===22&&team88.match.members[3].hp===19')
            assert a.locator('#team88').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            for p in (c,d):
                tap(p,'Покинуть бой 2×2');tap(p,'Подтвердить выход из 2×2');wait(p,'team88.match.left')
            wait(a,'team88.match.phase==="ended"&&team88.match.win===0')
            assert a.locator('#team88').get_by_text('Победа команды',exact=True).is_visible()
            with server.db() as conn:
                assert conn.execute('SELECT COUNT(*) FROM arena_rank_games').fetchone()[0]==0
            replay_id=a.evaluate('()=>team88.match.replay')
            assert replay_id
            tap(a,'Открыть повтор')
            mode=a.locator('#replay89')
            mode.get_by_text('2×2 · Два фланга',exact=True).wait_for()
            assert mode.get_by_text('Здоровье: 28 → 22 · защищено 7',exact=True).is_visible()
            assert mode.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            outsider=br.new_page()
            outsider.goto(url)
            outsider.wait_for_function('()=>started')
            assert outsider.evaluate("id=>request('/arena-replay?id='+id).then(r=>r.status)",replay_id)==404
            assert not errors,errors
            print('Четыре мобильных профиля: скрытые ходы, щит напарника, рестарт, выход, результат без рейтинга.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
