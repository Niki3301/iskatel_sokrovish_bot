"""Private online duel with two real mobile browser contexts and a server restart."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'arena.db'
        fields=('hp','rating','coins','xp','inventory','quest','power','wins','losses')
        baseline={}
        with server.db() as c:
            for n,name in enumerate(('Мох','Дым')):
                s=server.migrate(server.fresh())
                s.update(name=name,xp=9 if name=='Мох' else 400,coins=28,weapon_upgrade=8 if name=='Дым' else 0)
                c.execute('INSERT INTO players VALUES (?,?)',('arena-'+str(n),json.dumps(s)))
                baseline[name]={k:s[k] for k in fields}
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
                p.context.add_cookies([dict(name='purr',value='arena-'+str(n),url=url)])
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url)
                duel(p)
            tap(a,'Пепельный мост')
            tap(a,'Вызвать: Дым')
            tap(b,'Принять вызов')
            tap(a,'Хищник')
            wait(b,'arena73.match?.opponent_ready&&arena73.match.styles===null')
            tap(b,'Страж')
            wait(a,"arena73.match?.phase==='battle'")
            assert a.locator('#arena73 [data-tile=wall]').count()==6
            assert b.locator('#arena73 [data-tile=wall]').count()==6
            assert b.locator('#arena73').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert a.evaluate("()=>arena73.match.hp.join(',')")=='36,36'
            replay=a.evaluate("()=>({kind:'arena_turn',match:arena73.match.id,rev:arena73.match.rev,move:'pounce'})")
            tap(a,'Рывок')
            wait(b,'arena73.match?.opponent_ready&&!arena73.match.last&&!arena73.match.my_pick')
            assert a.request.post(url+'/act',data=replay).status==400
            b.context.set_offline(True)
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            b.context.set_offline(False)
            b.reload();duel(b)
            wait(b,'arena73.match?.opponent_ready&&arena73.match.turn===0')
            tap(b,'Перехват')
            wait(a,'arena73.match?.turn===1&&arena73.match.last.counters[0]==="перехват"')
            assert a.request.post(url+'/act',data=replay).status==400
            tap(a,'Сдаться')
            wait(b,'arena73.match?.phase==="ended"&&arena73.match.winner===1')
            tap(b,'Реванш')
            tap(a,'Принять реванш')
            tap(a,'Эхо');tap(b,'Хищник')
            wait(a,'arena73.match?.phase==="battle"&&arena73.match.turn===0')
            assert a.evaluate("()=>arena73.match.styles.join(',')")=='echo,predator'
            assert a.evaluate("()=>arena73.match.hp.join(',')")=='36,36'
            with server.db() as c:
                for (raw,) in c.execute('SELECT state FROM players'):
                    s=json.loads(raw)
                    assert {k:s[k] for k in fields}==baseline[s['name']]
                assert c.execute('SELECT COUNT(*) FROM standings').fetchone()==(0,)
            assert not errors,errors
            print('Два браузера: мост, приглашение, скрытый выбор, отказ повтора, перезапуск, перехват и реванш с новым стилем; мир и рейтинг прежние.')
        finally:
            br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
