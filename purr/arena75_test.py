"""Ranked arena through the real client in portrait and landscape, SQLite only."""
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'rank-browser.db'
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320))]
        errors=[]
        try:
            def duel(p):
                p.wait_for_function('()=>started')
                p.locator('[data-tab=team]').tap()
                p.locator('#arenaOpen73').tap()
                p.wait_for_function('()=>!!arena73')
            def tap(p,label):
                p.locator('#arena73').get_by_role('button',name=label,exact=True).tap()
            def wait(p,cond):
                p.wait_for_function('()=>!arenaBusy73&&('+cond+')')
            for n,p in enumerate((a,b)):
                p.set_default_timeout(12000)
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url)
                duel(p)
            assert a.locator('#arena73').get_by_text('Рейтинговые дуэли · Сезон',exact=False).is_visible()
            tap(a,'Встать в очередь')
            wait(a,'arena73.ranking.ticket&&!arena73.match')
            assert b.evaluate('()=>!arena73.match')
            a.reload();duel(a)
            wait(a,'arena73.ranking.ticket&&!arena73.match')
            tap(a,'Выйти из очереди')
            wait(a,'!arena73.ranking.ticket&&!arena73.match')
            tap(a,'Встать в очередь');tap(b,'Встать в очередь')
            wait(a,'arena73.match?.ranked&&arena73.match.phase==="choose"')
            wait(b,'arena73.match?.ranked&&arena73.match.phase==="choose"')
            assert a.evaluate('()=>arena73.match.season===arena73.ranking.season.id')
            tap(a,'Хищник');tap(b,'Страж')
            wait(a,'arena73.match?.phase==="battle"')
            wait(b,'arena73.match?.phase==="battle"')
            seat0,seat1=(a,b) if a.evaluate('()=>arena73.match.seat')==0 else (b,a)
            round=0
            def step(move0,move1):
                nonlocal round
                tap(seat0,move0);tap(seat1,move1);round+=1
                for p in (a,b):wait(p,'arena73.match?.turn==='+str(round))
            if a.evaluate('()=>arena73.match.map')=='yard':step('↑ Шаг','↑ Шаг')
            step('Шаг →','← Шаг')
            step('Шаг →','Блок')
            step('Удар','Удар')
            replay_id=a.evaluate('()=>arena73.match.id')
            assert a.evaluate("id=>request('/arena-replay?id='+id).then(r=>r.status)",replay_id)==404
            tap(a,'Сдаться')
            wait(b,'arena73.ranking.games===1&&arena73.match?.phase==="ended"')
            wait(a,'arena73.ranking.games===1&&arena73.match?.phase==="ended"')
            assert b.locator('#arena73').get_by_text('Ход '+str(round)+': получил 6 урона.',exact=False).count()==1
            assert b.locator('#arena73').get_by_role('button',name='Реванш',exact=True).count()==0
            for p in (a,b):
                assert p.evaluate('()=>arena73.ranking.calibration===1&&arena73.ranking.score===null')
                assert p.evaluate('()=>s.rating===1000') # classic PvP rating is separate
                tap(p,'Выйти из матча')
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            b.reload();duel(b)
            wait(b,'arena73.ranking.history.length===1&&arena73.ranking.calibration===1')
            b.locator('#arena73').get_by_text('Матчи сезона и таблица лидеров',exact=True).tap()
            assert b.locator('.arenaResult75').get_by_text('Победа',exact=False).is_visible()
            assert b.locator('#arena73').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert b.evaluate('()=>arena73.ranking.seasonHistory[0].season===arena73.ranking.season.id')
            with server.db() as c:
                assert c.execute('SELECT COUNT(*) FROM arena_rank_stats').fetchone()[0]==0
                assert c.execute('SELECT COUNT(*) FROM arena_season_stats').fetchone()[0]==2
            b.locator('#arena73').get_by_role('button',name='Закрыть',exact=True).tap()
            b.locator('#replayOpen89').tap()
            panel=b.locator('#replay89')
            panel.get_by_role('button',name='Открыть повтор',exact=True).tap()
            panel.get_by_text('Ход '+str(round)+'/'+str(round)+' · ключевой',exact=True).wait_for()
            panel.get_by_role('button',name='Назад на ход').tap()
            panel.get_by_text('Ход '+str(round-1)+'/'+str(round),exact=True).wait_for()
            assert panel.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Два браузера: пустая очередь без бота, выход и вход, живая дуэль, первый шаг калибровки, разбор удара, история после перезапуска.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
