"""Full dream loop on the web server and on the offline Yandex client."""
import os,tempfile
from pathlib import Path
from smoke import start,server,storage
from playwright.sync_api import sync_playwright

def dream(page,offline=False):
    page.click('#moonStart')
    page.wait_for_selector('#dream[open]')
    page.wait_for_function('()=>!busy')
    if not offline:
        page.screenshot(path='/tmp/night.png')
        uid=page.evaluate('s.moon.id')
        page.reload()
        page.wait_for_selector('#dream[open]')
        assert page.evaluate('s.moon.id')==uid
    for _ in range(25):
        phase=page.evaluate('s.moon.phase')
        if phase=='won':break
        if phase=='fight':selector='.moonGold'
        elif phase=='gift':selector='[data-move="'+('thorn' if page.evaluate('s.moon.wave')==0 else 'spring')+'"]'
        else:selector='[data-move="free"]'
        if phase=='fight' and not offline:
            move=page.locator('#dream '+selector).get_attribute('data-move')
            page.keyboard.press({'cut':'1','parry':'2','burst':'3'}[move])
        else:page.click('#dream '+selector)
        page.wait_for_function('()=>!busy')
    assert page.evaluate("s.moon.phase==='won'&&s.moons.cradle==='free'&&s.xp===24")
    page.click('[data-move="exit"]')
    page.wait_for_selector('#dream',state='hidden')
    if not offline:
        page.reload()
        page.wait_for_selector('#moonStart')
        assert page.evaluate("s.moons.cradle==='free'&&s.xp===24")

if __name__=='__main__':
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'moon.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        page=br.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(4000)
        page.goto('http://127.0.0.1:'+str(http.server_port))
        page.wait_for_selector('#moonStart')
        page.screenshot(path='/tmp/day.png')
        dream(page)
        page.evaluate('navigateTo(-3,2)')
        page.wait_for_function('()=>!busy&&!walk&&s.x===-3&&s.y===2')
        page.keyboard.press('q')
        page.wait_for_function('()=>!busy&&s.dodge')
        page.keyboard.press('Space')
        page.wait_for_function('()=>!busy&&s.wolf<35')
        assert page.evaluate('s.hp===100&&!s.dodge&&reaction.protectedHit')
        assert not errors,errors
        br.close();http.shutdown()
        print('Dream battle, choices, reward and resume passed')
