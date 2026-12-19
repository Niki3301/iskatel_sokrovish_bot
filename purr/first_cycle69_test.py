"""Fresh mobile and desktop profiles, through both story branches with no save fixtures."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path


def play(page, touch, url, tag):
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_default_timeout(21000)
    def hit(loc):
        loc.tap() if touch else loc.click()
    def button(label):
        hit(page.get_by_role('button',name=label,exact=True))
    def ready(check):
        page.wait_for_function('()=>started&&!busy&&('+check+')',timeout=20000)
    def log(text):
        print(f'{tag}: {text}',flush=True)
    def select(label):
        hit(page.locator('#fieldNav').get_by_role('button',name=label,exact=True))
    def at_action(label):
        route=page.get_by_role('button',name='К месту · '+label,exact=True)
        action=page.get_by_role('button',name=label,exact=True)
        route.or_(action).first.wait_for()
        if route.is_visible():
            hit(route)
        hit(action)
    try:
        page.goto(url)
        ready("s.first_night==='danger' && s.quest==='new' && s.witness.step===0")
        hit(page.locator('#combat_block'))
        ready('s.daily.guard')
        page.wait_for_timeout(480)
        hit(page.locator('#combat_strike'))
        hit(page.locator('#combat_spare'))
        ready("s.first_night==='spare'")
        key=page.evaluate('()=>s.public_id')
        log('blocked, attacked, spared the first shadow')
        if touch:
            # Approximate an embedded mobile ad inset; this is not a real ad session.
            page.evaluate("()=>{document.documentElement.dataset.platform='ya';document.documentElement.classList.add('embeddedMobile')}")
        hit(page.locator('#huntOpen'))
        select('Тайна')
        hit(page.get_by_role('button',name='По следу',exact=False))
        button('Отдать жителям' if touch else 'Забрать себе')
        ready("s.village.choices.cradle!==undefined && s.village.trophies.field==='held'")
        log('found the regional secret and earned a crafting trophy')
        select('Сюжет')
        at_action('Поговорить с Лиской')
        ready('s.witness.step===1')
        for step,label in enumerate(('Осмотреть корни','Поднять бубенчик'),2):
            at_action(label)
            ready(f's.witness.step==={step}')
        if touch:
            page.set_viewport_size(dict(width=844,height=390))
            assert page.locator('#huntBook').is_visible()
            assert page.evaluate("()=>$('huntBook').scrollWidth<=$('huntBook').clientWidth+1")
        route=page.get_by_role('button',name='К месту · Вернуться к костру',exact=True)
        if route.count() and route.is_visible():
            hit(route)
        finish=page.get_by_role('button',name='Повесить у костра · +2 доверия Лиски',exact=True) if touch else page.get_by_role('button',name='Оставить себе · +1 эссенция',exact=True)
        hit(finish)
        ready('s.witness.step===4 && s.witness.sequel.step===0')
        at_action('Выслушать Лиску')
        ready('s.witness.sequel.step===1')
        if touch:
            hit(page.get_by_role('button',name='Попросить Пушка разведать тропу',exact=False))
            ready('s.witness.sequel.cache')
            button('К тайнику Пушка')
            button('Открыть тайник Пушка')
            ready('!s.witness.sequel.cache')
        for step in (2,3):
            label=page.evaluate('()=>s.witness.sequel.label')
            at_action(label)
            ready(f's.witness.sequel.step==={step}')
        log('completed the two story chapters after moving through map waypoints')
        select('Дом')
        if page.get_by_role('button',name='Вернуться к костру',exact=True).is_visible():
            button('Вернуться к костру')
        forge=page.locator('#huntBook section').filter(has=page.get_by_text('Кузница · 0/3',exact=True))
        hit(forge.get_by_role('button',name='Построить · 3 прип.',exact=True).last)
        ready('s.village.levels.forge===1')
        button('Создать: Кожа · Плащ')
        ready("s.loot.some(i=>i.crafted==='field')")
        before=page.evaluate('()=>({key:s.public_id,xp:s.xp,supplies:s.village.supplies,id:s.loot.find(i=>i.crafted==="field").id})')
        page.reload()
        ready("s.witness.sequel.step===3 && s.village.trophies.field==='used'")
        after=page.evaluate('()=>({key:s.public_id,xp:s.xp,supplies:s.village.supplies,id:s.loot.find(i=>i.crafted==="field").id})')
        assert key==before['key'] and before==after, (before,after)
        assert not errors,errors
        log('crafting and reload preserve identity, XP, inventory and completed chapters')
    except Exception:
        print(page.evaluate("""()=>({state:s&&[s.first_night,s.x,s.y,s.hp,s.energy,s.witness?.step,s.witness?.sequel?.step],
          route:target,fieldTarget,modal:$('huntBook').open, text:$('huntBody').innerText.slice(0,1000),msg:$('msg').innerText})"""),flush=True)
        raise


def run():
    assert not storage.URL
    profile=os.getenv('PURR_PROFILE','all')
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'fresh.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        url=f'http://127.0.0.1:{http.server_port}'
        try:
            if profile in ('all','mobile'):
                play(br.new_page(viewport=dict(width=390,height=755),is_mobile=True,has_touch=True,
                                 reduced_motion='reduce'),True,url,'mobile')
            if profile in ('all','desktop'):
                play(br.new_page(viewport=dict(width=1366,height=768),reduced_motion='reduce'),False,url,'desktop')
        finally:
            br.close();http.shutdown();http.server_close()


if __name__=='__main__':
    run()
