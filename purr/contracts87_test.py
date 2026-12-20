"""Buyer and maker use the real browser and private world persistence."""
import json
import threading
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'jobs.db'
        with server.db() as c:
            for tok,name,coins,items,hp in [('buyer','Мох',500,['Лечебная трава']*3,60),('maker','Дым',0,['Лечебная трава'],100)]:
                state=server.migrate(dict(server.fresh(),region='cradle',x=24,y=22,name=name,coins=coins,inventory=items,hp=hp))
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
                p.goto(url);p.wait_for_function('()=>started&&!!jobs87')
            def modal(p):
                p.locator('#jobsOpen87').tap()
                p.locator('#jobs87').wait_for()
            def tap(p,label):
                p.locator('#jobs87').get_by_role('button',name=label,exact=True).tap()
            def wait(p,cond):
                p.wait_for_function('()=>started&&!!jobs87&&!busy&&!jobBusy87&&('+cond+')',timeout=40000)
            for p,k in ((a,'buyer'),(b,'maker')):
                p.context.add_cookies([dict(name='purr',value=k,url=url)])
                p.add_init_script("localStorage.setItem('purr.quality','low')")
                p.on('pageerror',lambda e: errors.append(str(e)))
                boot(p);modal(p)
            for total in (8,16,24):
                tap(a,'Сдать траву за 8 жетонов');wait(a,f'jobs87.balance==={total}&&s.coins===500')
            a.locator('#jobs87 input[type=number]').fill('16');tap(a,'Выставить заказ')
            wait(a,"jobs87.balance===8&&s.coins===500&&jobs87.mine[0]?.status==='open'")
            tap(b,'Взять заказ');wait(b,"jobs87.mine[0]?.status==='taken'")
            tap(b,'Изготовить')
            wait(b,"jobs87.mine[0]?.status==='sealed'&&s.inventory.length===0")
            a.context.set_offline(True)
            http.shutdown();http.server_close()
            with server.lock:server.presence.clear()
            http=server.ThreadingHTTPServer((host,port),server.Handler)
            threading.Thread(target=http.serve_forever,daemon=True).start()
            b.reload();wait(b,"jobs87.mine[0]?.status==='sealed'");modal(b)
            tap(b,'К отметке: Сигнальный перрон · Депо')
            wait(b,'!target&&!walk&&closeTo(...jobs87.places.depot)')
            modal(b);tap(b,'Сдать посылку')
            wait(b,"jobs87.balance===16&&s.coins===0&&jobs87.mine[0]?.status==='done'")
            a.context.set_offline(False)
            a.reload();wait(a,"s.inventory.includes('Походная мазь')&&jobs87.balance===8&&s.coins===500");modal(a)
            tap(a,'Использовать: Походная мазь')
            wait(a,"s.hp===95&&!s.inventory.includes('Походная мазь')")
            a.locator('#jobs87 input[type=number]').fill('8');tap(a,'Выставить заказ');wait(a,"jobs87.balance===0&&jobs87.mine[0]?.status==='open'")
            tap(a,'Отменить заказ');tap(a,'Подтвердить')
            wait(a,"jobs87.balance===8&&s.coins===500&&jobs87.mine[0]?.status==='cancelled'")
            assert a.locator('#jobs87').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert b.locator('#jobs87').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Два мобильных профиля: резерв, изготовление, перезапуск, настоящий маршрут, офлайн-доставка, расходник, возврат жетонов.',flush=True)
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
