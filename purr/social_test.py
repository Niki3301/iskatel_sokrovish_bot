"""Two independent browsers trade server-generated drops on an isolated server."""
import os, tempfile, json
from pathlib import Path
from smoke import sync_playwright, start, server, storage

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'test.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        url='http://127.0.0.1:'+str(http.server_port)
        a,b=[br.new_page(viewport={'width':390,'height':844}) for _ in range(2)]
        errors=[]
        for page in [a,b]:
            page.set_default_timeout(9000)
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto(url)
            page.wait_for_selector('#route button')
        for page in (a,b):
            page.click('#route button')
            page.get_by_text('Помочь Лиске',exact=True).click()
            page.wait_for_function("()=>!busy&&s.quest==='help'&&!walk")
            page.evaluate('goCamp()')
            page.wait_for_function('()=>!busy&&!walk&&s.x===0&&s.y===0')
            page.click('[data-tab=play]')
            page.click('#convoy summary')
            page.get_by_text('Отдать · Трава',exact=True).click()
            page.wait_for_function('()=>!busy&&s.convoy_day===s.daily.day')
        for page in (a,b):
            page.get_by_text('Забрать награду',exact=True).click()
            page.wait_for_function('()=>!busy&&s.coins===12&&s.essence===1')
        print('Shared caravan delivered by two players')
        with server.db() as c:
            for i,(token,data) in enumerate(list(c.execute('SELECT token,state FROM players'))):
                s=json.loads(data)
                s.update(x=-3,y=2,wolf=1,name=['Мох','Дым'][i])
                server.act(s,dict(kind='attack'))
                c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),token))
        def open_tab(page):
            page.reload()
            page.wait_for_selector('#route button')
            page.click('[data-tab=team]')
            page.click('#exchange summary')
            return page.evaluate('s.loot[0].id')
        first,second=open_tab(a),open_tab(b)
        def click(page,label):
            page.locator('#exchange').get_by_text(label,exact=False).first.click()
        click(a,'Предложить')
        click(b,'Изменить предложение')
        click(a,'Подтвердить обмен')
        click(b,'Подтвердить обмен')
        for page,item in [(a,second),(b,first)]:
            page.wait_for_function('v=>s.loot.length===1&&s.loot[0].id===v',arg=item)
        assert not errors,errors
        print('Two browser profiles exchanged loot')
        br.close()
        http.shutdown()

if __name__=='__main__':run()
