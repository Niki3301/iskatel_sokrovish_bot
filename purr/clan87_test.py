"""Three mobile profiles: a clan with two players and an independent home."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'clan.db'
        with server.db() as c:
            for tok,name,x,y in [('a','Мох',24,22),('b','Дым',24,22),('c','Искра',0,0)]:
                state=server.migrate(dict(server.fresh(),region='cradle',x=x,y=y,name=name,
                                     inventory=['Лечебная трава']*6,field86={'won':['stone']}))
                c.execute('INSERT INTO players VALUES (?,?)',(tok,json.dumps(state)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b,d=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320),(390,750))]
        errors=[]
        try:
            def boot(p):
                p.goto(url);p.wait_for_function('()=>started&&!!clan87')
            def modal(p):
                p.locator('#clanOpen87').tap()
                p.locator('#clan87').wait_for()
            def tap(p,label):
                p.wait_for_function('()=>!busy&&!clanBusy87&&!paused')
                p.locator('#clan87').get_by_role('button',name=label,exact=True).click()
            def wait(p,cond):
                p.wait_for_function('()=>started&&!!clan87&&!busy&&!clanBusy87&&('+cond+')',timeout=20000)
            for p,k in ((a,'a'),(b,'b'),(d,'c')):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
            a.locator('#clan87 input').fill('Дикий Дозор');tap(a,'Создать клан')
            wait(a,"clan87.group?.role==='leader'")
            tap(a,'Пригласить: Дым')
            wait(b,"clan87.invites.length===1&&clan87.group===null")
            tap(b,'Вступить: Дикий Дозор');wait(b,"clan87.group?.role==='member'")
            tap(b,'Внести траву');wait(b,'clan87.group.stock===1')
            assert b.locator('#clan87').get_by_role('button',name='Построить: Мастерская').count()==0
            tap(a,'Назначить интендантом: Дым')
            wait(b,"clan87.group.role==='keeper'")
            for n in range(2,4):tap(b,'Внести траву');wait(b,f'clan87.group.stock==={n}')
            tap(b,'Построить: Мастерская')
            wait(b,"clan87.group.projects.includes('shop')&&clan87.group.stock===0")
            tap(b,'Сделать: Походная мазь');wait(b,"s.inventory.includes('Походная мазь')")
            tap(d,'Обустроить лагерь');wait(d,'clan87.home.built')
            tap(d,'Выставить: Осколок дозорного');wait(d,"clan87.home.trophy==='stone'&&clan87.group===null")
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            for p in (a,b,d):p.reload();wait(p,'!!clan87');modal(p)
            wait(b,"clan87.group.projects.includes('shop')&&clan87.group.role==='keeper'")
            wait(d,"clan87.home.trophy==='stone'&&clan87.group===null")
            tap(a,'Передать лидерство: Дым');tap(a,'Подтвердить: Передать лидерство: Дым')
            wait(b,"clan87.group.role==='leader'")
            wait(a,"clan87.group.role==='member'")
            tap(a,'Покинуть клан');tap(a,'Подтвердить: Покинуть клан')
            wait(a,'clan87.group===null')
            wait(b,'clan87.group.members.length===1')
            assert b.locator('#clan87').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Два участника и отдельный лагерь: приглашение, права, вклад, мастерская, трофей, перезапуск, смена главы и выход.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
