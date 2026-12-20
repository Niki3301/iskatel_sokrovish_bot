"""Fresh mobile profiles share a code but keep separate attempts."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path
from test_trials89 import solution

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'trial.db'
        with server.db() as c:
            for tok,name,weapon in [('a','Мох','Лунный коготь'),('b','Дым',None)]:
                state=server.migrate(dict(server.fresh(),region='cradle',x=0,y=0,name=name,weapon=weapon))
                c.execute('INSERT INTO players VALUES (?,?)',(tok,json.dumps(state)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,reduced_motion='reduce')
             for w,h in ((390,750),(568,320))]
        errors=[]
        try:
            def boot(p):
                p.goto(url);p.wait_for_function('()=>started')
            def modal(p):
                p.locator('[data-tab=team]').tap()
                p.locator('#trialsOpen89').tap()
                p.wait_for_function('()=>!!trials89')
            def tap(p,label):
                p.wait_for_function('()=>!busy&&!trialsBusy89&&!paused')
                p.locator('#trials89').get_by_role('button',name=label,exact=True).click()
            def wait(p,cond):
                p.wait_for_function('()=>started&&!!trials89&&!busy&&!trialsBusy89&&('+cond+')',timeout=20000)
            def same_start(a,b):
                def state(p):
                    v=p.evaluate('()=>trials89.run')
                    for key in ('id',):v.pop(key)
                    return v
                assert state(a)==state(b)
            for p,k in ((a,'a'),(b,'b')):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
                tap(p,'Начать испытание недели');wait(p,"trials89.run?.kind==='weekly'")
            same_start(a,b)
            initial=a.evaluate('()=>trials89.run')
            for n,key in enumerate(solution(initial),1):
                label=a.evaluate('key=>trials89.run.moves.find(x=>x.key===key).label',key)
                tap(a,label);wait(a,f'trials89.run.rev==={n}')
            wait(a,"trials89.run.result==='win'&&trials89.personal.turns===trials89.run.rev")
            assert b.evaluate('()=>trials89.run.rev===0')
            tap(a,'Назад к испытаниям')
            wait(a,'trials89.run===null')
            tap(a,'Создать код')
            wait(a,'trials89.codes.length===1')
            code=a.locator('#trialCodes89 code').inner_text()
            tap(a,'Пройти свой код')
            wait(a,"trials89.run?.kind==='code'")
            tap(b,'Сбросить попытку')
            wait(b,'trials89.run===null')
            b.locator('#trials89').get_by_label('Код друга').fill(code)
            tap(b,'Пройти по коду')
            wait(b,"trials89.run?.kind==='code'")
            same_start(a,b)
            b.reload();b.wait_for_function('()=>started');modal(b)
            wait(b,'trials89.run?.code==='+json.dumps(code))
            assert b.locator('#trials89').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Два мобильных профиля: равный недельный старт, зачёт победы, общий код и независимый прогресс после обновления.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
