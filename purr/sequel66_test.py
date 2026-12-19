"""The existing mobile journal starts the new chapter and the scout points to a real find."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path, json
from time import time
import witness

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'story66.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        try:
            p=br.new_page(viewport={'width':390,'height':750},has_touch=True,is_mobile=True)
            errors=[];p.set_default_timeout(12000);p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto(f'http://127.0.0.1:{http.server_port}')
            p.wait_for_function('()=>started')
            with server.db() as c:
                s=server.migrate(json.loads(c.execute('SELECT state FROM players').fetchone()[0]))
                s.update(first_night='flee',wild_at=time()+180,energy=100)
                s['witness_log'].update(stage=4,rev=4,opening='Прошлая глава сохранена.',choice='share')
                s['village']['choices']['cradle']=0
                c.execute('UPDATE players SET state=?',(json.dumps(s),))
            p.reload();p.wait_for_function('()=>started&&s.witness?.sequel?.step===0')
            p.tap('[data-tab=journal]')
            p.locator('#storyJournal66').get_by_role('button',name='Открыть главу').tap()
            p.get_by_role('button',name='Выслушать Лиску').tap()
            p.wait_for_function('()=>s.witness.sequel.step===1&&!busy')
            p.get_by_role('button',name='Попросить Пушка разведать тропу',exact=False).tap()
            p.wait_for_function('()=>s.witness.sequel.cache&&s.energy===97&&!busy')
            p.get_by_role('button',name='К тайнику Пушка',exact=True).tap()
            p.get_by_role('button',name='Открыть тайник Пушка',exact=True).tap()
            p.wait_for_function('()=>!s.witness.sequel.cache&&s.village.supplies===6&&!busy')
            p.get_by_role('button',name='К месту · Починить сигнальный фонарь').tap()
            p.get_by_role('button',name='Починить сигнальный фонарь',exact=True).tap()
            p.wait_for_function('()=>s.witness.sequel.step===2&&!busy')
            p.set_viewport_size({'width':844,'height':390})
            p.get_by_role('button',name='К месту · Передать Лиске фитиль').tap()
            p.get_by_role('button',name='Передать Лиске фитиль',exact=True).tap()
            p.wait_for_function('()=>s.witness.sequel.step===3&&s.xp===18&&!busy')
            p.reload()
            p.wait_for_function('()=>started&&s.witness.sequel.step===3&&s.xp===18')
            p.tap('[data-tab=journal]')
            assert p.locator('#storyJournal66').get_by_text('У переправы горит сигнальный фонарь.',exact=False).is_visible()
            assert not errors,errors
            print('Journal → Liska → scout → walked to cache and bridge → returned → reload')
        finally:br.close();http.shutdown();http.server_close()

if __name__=='__main__':run()
