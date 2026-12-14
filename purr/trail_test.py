"""Follow the peaceful route using the same touch controls as a player."""
from smoke import sync_playwright, start, server, storage, Path, os, tempfile

def peaceful(page,online):
    states=[(2,1,'Помочь Лиске',"s.quest==='help'"),(-3,2,'Вылечить волка','s.companion'),
            (2,1,'Задание · пропавшая сумка',"s.hunt==='active'"),(1,3,'Дать Дымку',"s.trail==='scent'"),
            (5,-3,'Отвлечь кабана',"s.trail==='found'"),(2,1,'Вернуть сумку Лиске',"s.trail==='returned'")]
    for x,y,label,goal in states:
        page.click('#route button')
        page.wait_for_function(f'()=>!busy&&!walk&&s.x==={x}&&s.y==={y}',timeout=8500)
        page.locator('#actions button').filter(has_text=label).click()
        page.wait_for_function('()=>!busy&&'+goal)
        if online and label=='Дать Дымку':
            page.reload()
            page.wait_for_selector('#route button')
            assert page.evaluate("s.companion&&s.trail==='scent'")
    assert page.evaluate("s.hunt==='done'&&s.coins===12&&!s.daily.kills&&!s.loot.length")
    assert 'Дымок' in page.inner_text('#dialogue')
    if online:page.screenshot(path='/tmp/companion.png')
    print('Peaceful story, no kills, companion OK',online)

if __name__=='__main__':
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'story.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        page.set_default_timeout(6000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+str(http.server_port))
        peaceful(page,True)
        assert not errors,errors
        br.close();http.shutdown()
