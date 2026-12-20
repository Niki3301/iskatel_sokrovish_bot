"""Mobile UI: hunt a fleeing enemy, then exploit the guardian's environment."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'field.db'
        with server.db() as c:
            for tok,x,y in [('runner',30,20),('stone',48,4)]:
                state=server.migrate(dict(server.fresh(),region='cradle',x=x,y=y))
                c.execute('INSERT INTO players VALUES (?,?)',(tok,json.dumps(state)))
        http=start()
        host,port=http.server_address
        url=f'http://{host}:{port}'
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        a,b=[br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True,reduced_motion='reduce') for _ in range(2)]
        errors=[]
        try:
            def boot(p):
                p.goto(url);p.wait_for_function('()=>started&&!!exp77')
            def modal(p):
                p.locator('#expOpen77').tap()
                p.locator('#exp77').wait_for()
            def box(p):
                return p.locator('#exp77 .field86Panel')
            def wait(p,cond):
                p.wait_for_function('()=>started&&!busy&&!expBusy77&&('+cond+')',timeout=40000)
            def step(p,key):
                opt=p.evaluate('k=>s.field86Panel.run.options.find(o=>o.key===k)',key)
                assert opt,opt
                if not opt['near']:
                    box(p).get_by_role('button',name='К отметке: '+opt['point'][2],exact=True).tap()
                    wait(p,'!target&&!walk&&s.field86Panel.run.options.some(o=>o.near&&o.key==='+json.dumps(key)+')')
                    modal(p)
                n=p.evaluate('()=>s.field86Panel.run.rev')
                box(p).get_by_role('button',name=opt['label'],exact=True).tap()
                wait(p,f's.field86Panel.run.rev==={n+1}')
            for p,k in ((a,'runner'),(b,'stone')):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
            box(a).get_by_role('button',name='Начать: Сажевый беглец').tap()
            wait(a,"s.field86Panel.run?.phase==='watch'")
            step(a,'watch')
            for n in range(2):
                key='left' if 'слева' in a.evaluate('()=>s.field86Panel.run.hint') else 'right'
                step(a,key)
            step(a,'tag')
            wait(a,"s.field86.won.includes('runner')&&s.coins===18")
            assert b.evaluate("()=>s.field86Panel.run===null")
            print('Депо: два физических перехвата по следу, сеть, награда.',flush=True)
            box(b).get_by_label('Полевой комплект').select_option('caravan')
            box(b).get_by_role('button',name='Начать: Гранитный дозорный').tap()
            wait(b,"s.field86Panel.run?.phase==='lure'")
            step(b,'lure')
            key='west' if 'западный' in b.evaluate('()=>s.field86Panel.run.hint') else 'east'
            step(b,key)
            b.set_viewport_size(dict(width=568,height=320))
            b.reload();wait(b,"s.field86Panel.run?.phase==='shock'&&!!exp77");modal(b)
            assert b.locator('#exp77').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            step(b,'cover');step(b,'core')
            wait(b,"s.field86.won.includes('stone')&&s.coins===22")
            assert a.evaluate("()=>!s.field86.won.includes('stone')")
            assert not errors,errors
            print('Шпиль: приманка, упор, обвал после поворота и обновления, ядро, личная награда.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
