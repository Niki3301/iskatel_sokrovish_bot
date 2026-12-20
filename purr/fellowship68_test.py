"""Existing SQLite save and two independent mobile clients over link/server restart."""
import json
import sqlite3
import threading
import time

from smoke import sync_playwright, server, storage, tempfile, start, os, Path


def legacy(path):
    # v5 world as shipped in the previous review: no fellowship tables,
    # no workshop flags and no per-player group rewards.
    with sqlite3.connect(path) as db:
        for stmt in storage.schema:
            if 'fellowship' not in stmt:
                db.execute(stmt)
        db.execute('PRAGMA user_version=5')
        for seat,name in enumerate(('Мох','Дым'),1):
            s=server.migrate(server.fresh())
            s.update(name=name,quest='help',hp=87,xp=35,coins=17,first_night='flee',
                     wild_at=time.time()+3600,pack=[],inventory=['Лечебная трава'])
            s['village'].update(choices={'cradle':0},maps={'cradle':{'level':1,'pos':[7,6]}})
            s['village'].pop('trophies',None)
            assert 'fellowship_trail_68' not in s
            db.execute('INSERT INTO players VALUES (?,?)',('old-session-'+str(seat),json.dumps(s)))


def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'old.db'
        legacy(server.DB)
        http=start()
        port=http.server_port
        url=f'http://127.0.0.1:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport={'width':390,'height':750},
                         has_touch=True,is_mobile=True,reduced_motion='reduce') for _ in range(2)]
        errors=[]
        try:
            def team(p):
                p.locator('[data-tab=team]').tap()
            def button(p,label):
                return p.locator('#party68').get_by_role('button',name=label,exact=True)
            def wait_state(p,expr):
                p.wait_for_function('()=>started&&!busy&&('+expr+')')
            for seat,p in enumerate((a,b),1):
                p.set_default_timeout(10000)
                p.context.add_cookies([{'name':'purr','value':'old-session-'+str(seat),'url':url}])
                p.on('pageerror',lambda e: errors.append(str(e)))
                p.goto(url)
                wait_state(p,"s.coins===17&&s.hp===87&&s.quest==='help'&&s.village.maps.cradle.pos[0]===7")
                assert p.evaluate("()=>s.village.trophies.field==='held'&&s.village.trophies.depth==='held'")
                team(p)
            a.locator('#party68').get_by_text('Вдвоём',exact=False).wait_for()
            with sqlite3.connect(server.DB) as db:
                assert db.execute('PRAGMA user_version').fetchone()==(17,)
            button(a,'Пригласить · Дым').tap()
            button(b,'Принять · Мох').tap()
            button(a,'Начать Тропу дозора').tap()
            button(a,'Подтвердить отметку').tap()
            button(b,'Подтвердить отметку').tap()
            for p in (a,b):
                wait_state(p,'party68?.trail?.step===1')
                button(p,'К отметке').tap()
                wait_state(p,'closeTo(1,3)&&!walk&&!target')
                team(p)
            button(b,'Подтвердить отметку').tap()
            wait_state(a,'party68?.trail?.ready===1')
            b.context.set_offline(True)
            a.context.set_offline(True)
            a.get_by_text('Связь потеряна.',exact=False).wait_for()
            http.shutdown()
            http.server_close()
            with server.lock:
                server.presence.clear()
            http=server.ThreadingHTTPServer(('127.0.0.1',port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            a.context.set_offline(False)
            wait_state(a,'party68?.trail?.step===1&&party68?.members.find(m=>m.name==="Дым")?.online===false')
            button(a,'Подтвердить отметку').tap()
            wait_state(a,'party68?.trail?.step===1&&party68.trail.ready===2')
            b.context.set_offline(False)
            b.set_viewport_size({'width':568,'height':320})
            b.reload()
            wait_state(b,'party68?.trail?.step===1&&party68.trail.mine&&closeTo(1,3)')
            team(b)
            button(b,'Сверить готовность').tap()
            for p in (a,b):
                wait_state(p,'party68?.trail?.step===2')
                button(p,'К отметке').tap()
                wait_state(p,'closeTo(6,5)&&!walk&&!target')
                team(p)
            b_run=b.evaluate('()=>party68.trail.run')
            button(a,'Подтвердить отметку').tap()
            button(b,'Подтвердить отметку').tap()
            for p in (a,b):
                wait_state(p,'party68?.trail?.done&&s.fellowship_trail_68&&s.xp===53&&s.village.supplies===8')
            replay=b.request.post(url+'/act',data=dict(kind='party_trail_mark',run=b_run,step=2))
            assert replay.status==400,replay.text()
            b.reload()
            wait_state(b,'party68?.trail?.done&&s.xp===53&&s.fellowship_trail_68')
            team(b)
            button(b,'Покинуть группу').tap()
            wait_state(b,'party68?.size===0')
            wait_state(a,'party68?.size===0')
            assert not errors,errors
            print('v5 save → two mobile characters → invite → three shared waypoints → offline + server restart → reload → one payout each → leave')
        finally:
            br.close()
            http.shutdown()
            http.server_close()


if __name__=='__main__':
    run()
