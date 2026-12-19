"""Exercise the actual mobile backpack and merchant with isolated saves."""
from smoke import start, server, storage
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile, os, json

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        server.SAVE_KEY=os.urandom(32)
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':320,'height':640},has_touch=True,is_mobile=True)
        page.set_default_timeout(10000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        url=f'http://127.0.0.1:{http.server_port}'
        page.goto(url)
        page.wait_for_function('()=>started')
        with server.db() as conn:
            state=json.loads(conn.execute('SELECT state FROM players').fetchone()[0])
            def item(id,name,slot,bonus,set_name=None):
                return dict(id=id,name=name,slot=slot,bonus=bonus,set=set_name,rarity='Редкий',value=8)
            state.update(x=2,y=1,coins=6,weapon='Костяной коготь',loot=[
                item('old','Коготь чащи','weapon',3,'Чаща'),
                item('new','Коготь прилива','weapon',6),
                item('armor','Панцирь чащи','armor',4,'Чаща'),
                item('ring','Кольцо чащи','accessory',2,'Чаща'),
            ],equipped_loot={'weapon':'old','armor':'armor','accessory':'ring'})
            conn.execute('UPDATE players SET state=?',(json.dumps(state),))
        page.reload()
        page.wait_for_function('()=>started && s?.coins===6')
        page.tap('[data-tab=pack]')
        loot=page.locator('#lootPanel')
        loot.get_by_role('button',name='Оружие',exact=True).tap()
        assert loot.locator('.lootCard62').count()==2
        loot.get_by_role('button',name='Сравнить',exact=True).tap()
        assert loot.get_by_text('Итог с учётом комплектов: +3 к урону / -5 к защите',exact=True).is_visible()
        assert loot.get_by_text('«Чаща»: 3/3 → 2/3',exact=True).is_visible()
        assert page.evaluate('s.equipped_loot.weapon==="old"') # inspection never equips
        for w,h in [(844,390),(568,320),(320,640)]:
            page.set_viewport_size({'width':w,'height':h})
            assert page.evaluate('document.body.scrollWidth <= innerWidth && document.querySelector("#pack").scrollWidth <= document.querySelector("#pack").clientWidth')
            assert loot.locator('.lootCompare62').is_visible()
        loot.get_by_role('button',name='Надеть',exact=True).tap()
        page.wait_for_function('()=>s.equipped_loot.weapon==="new"&&!busy')
        loot.get_by_role('button',name='Надето',exact=True).tap()
        assert loot.locator('.lootCard62').count()==3
        assert loot.get_by_text('Коготь прилива',exact=True).is_visible()
        assert not loot.get_by_text('Коготь чащи',exact=True).count()
        page.get_by_text('Торговля с Лиской',exact=True).tap()
        shop=page.locator('#shop')
        assert shop.get_by_role('button',name='Купить · 12 монет').is_disabled()
        assert shop.get_by_text('Уже есть оружие').is_visible()
        with page.expect_response(lambda r:r.url.endswith('/act') and r.request.method=='POST') as rejected:
            page.route('**/act',lambda route:route.fulfill(status=400,json={'error':'test rejected trade'}))
            shop.get_by_role('button',name='Купить · 5 монет').tap()
        assert rejected.value.status==400
        shop.get_by_role("status").get_by_text("Сделка не прошла. Баланс не изменён.",exact=True).wait_for()
        page.unroute('**/act')
        page.wait_for_function('()=>!busy')
        assert page.evaluate('s.coins===6 && s.equipped_loot.weapon==="new"')
        shop.get_by_role('button',name='Купить · 5 монет').tap()
        page.wait_for_function('()=>s.coins===1&&!busy')
        assert shop.get_by_text('В рюкзаке: 1',exact=True).is_visible()
        assert shop.get_by_text('Не хватает 4 монет',exact=True).is_visible()
        page.reload()
        page.wait_for_function('()=>started && s?.equipped_loot.weapon==="new" && s.coins===1')
        assert not errors,errors
        print('Filters, set-aware preview, three phone viewports, rejected and successful trade, saved equip passed')
        br.close()
        http.shutdown()

if __name__=='__main__':run()
