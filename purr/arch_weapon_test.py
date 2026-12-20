"""Fresh mobile player walks to Old Arch, practices, rotates and reconnects."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'arch.db'
        host=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=750),is_mobile=True,has_touch=True,reduced_motion='reduce')
        p.set_default_timeout(12000)
        errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
        dlg=p.locator('#archWeapon')
        try:
            def wait(expr):
                p.wait_for_function('()=>started&&!busy&&('+expr+')',timeout=45000)
            def tap(label):
                dlg.get_by_role('button',name=label,exact=True).tap()
            p.goto(f'http://127.0.0.1:{host.server_port}')
            wait("s.x===0&&s.y===0&&s.quest==='new'")
            assert p.locator('#archWeaponOpen').is_hidden()
            assert p.evaluate("""async()=>{
              const r=await request('/act',{method:'POST',headers:{'Content-Type':'application/json'},
                body:JSON.stringify({kind:'arch_weapon_start',kit:'claws'})});
              return r.status===400&&(await r.json()).error.includes('Подойди');
            }""")
            p.evaluate('navigateTo(11,14)')
            wait("s.x===11&&s.y===14&&!target&&s.archWeapon.accessible&&s.quest==='new'")
            world="()=>[s.hp,s.xp,s.coins,s.quest,s.weapon,s.loot.length,s.rating,!!s.dojo.run]"
            original=p.evaluate(world)
            p.locator('#archWeaponOpen').tap()
            tap('Когти · войти в окно')
            p.wait_for_function("()=>document.activeElement?.textContent.includes('Сторож открыт. Сократи')")
            tap('Шаг →')
            tap('Рваная серия')
            wait("s.archWeapon.run.prepared==='recover'&&s.archWeapon.run.fx.damage===11")
            assert dlg.get_by_role('button',name='Удар',exact=True).is_disabled()
            tap('Блок')
            wait("s.archWeapon.run.status==='passed'&&s.archWeapon.run.fx.harm===5")
            tap('Цепь · управлять дистанцией')
            tap('← Шаг')
            wait("s.archWeapon.run.status==='retry'")
            tap('Повторить попытку')
            tap('Зацеп')
            wait("s.archWeapon.run.rival===2&&s.archWeapon.run.fx.damage===0")
            tap('← Шаг')
            wait("s.archWeapon.run.status==='passed'&&s.archWeapon.run.fx.harm===0")
            tap('Молот · сбить выпад')
            tap('Поднять молот')
            wait("s.archWeapon.run.prepared==='hammer'")
            p.set_viewport_size(dict(width=690,height=360))
            assert dlg.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            p.reload()
            wait("s.archWeapon.run.prepared==='hammer'&&s.archWeapon.run.rev===1")
            p.locator('#archWeaponOpen').tap()
            assert dlg.locator('[data-arch-sentry]').get_by_text('Сторож',exact=True).is_visible()
            r=dlg.locator('.arch-sentry130[data-ready="true"]')
            r.wait_for()
            assert r.get_attribute('data-frame')=='2'
            assert 'arch-sentry130.webp' in r.evaluate('e=>getComputedStyle(e).backgroundImage')
            if shot:=os.environ.get('PURR130_SHOT'):p.screenshot(path=shot)

            assert p.evaluate("""async()=>{
              const r=s.archWeapon.run;
              const response=await request('/act',{method:'POST',headers:{'Content-Type':'application/json'},
                body:JSON.stringify({kind:'arch_weapon_turn',run:r.id,rev:0,action:'slam'})});
              return response.status===400&&(await response.json()).error.includes('уже изменился');
            }""")
            tap('Обрушить молот')
            wait("s.archWeapon.completed.length===3&&s.archWeapon.run.fx.damage===15&&s.archWeapon.run.fx.harm===0")
            assert p.evaluate(world)==original
            assert dlg.get_by_text('Все три оружия испытаны.',exact=True).is_visible()
            tap('Прервать попытку')
            tap('Закрыть')
            p.evaluate('navigateTo(9,14)')
            wait('s.x===9&&s.y===14&&!target')
            assert p.locator('#archWeaponOpen').is_hidden()
            assert not errors,errors
            print('Fresh cradle → Old Arch; claws 11 + recovery, chain pull/evade + retry, hammer 15 after rotation/reload; stale rejected; no world or rank changes.')
        finally:br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
