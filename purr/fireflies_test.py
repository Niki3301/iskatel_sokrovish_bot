from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'lights.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport=dict(width=390,height=658),has_touch=True,is_mobile=True)
        p.set_default_timeout(6000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#combat_strike')
        p.evaluate("""()=>{document.documentElement.dataset.platform='ya';document.documentElement.classList.add('embeddedMobile');navigateTo(2,1)}""")
        p.wait_for_function('()=>s.x===2&&s.y===1&&!walk&&!busy&&!target')
        p.screenshot(path='/tmp/dock44.jpg')
        p.tap('#openPrefs')
        for w,h in [(390,658),(320,530),(844,390)]:
            p.set_viewport_size(dict(width=w,height=h))
            p.wait_for_timeout(100)
            for pct in [0,.5,1]:
                assert p.evaluate("""pct=>{
                  const box=document.querySelector('aside');box.scrollTop=box.scrollHeight*pct;
                  const tab=$('heroTabs').getBoundingClientRect(),title=document.querySelector('#hero h2').getBoundingClientRect();
                  return tab.y>=title.bottom-1&&[...$('heroTabs').children,$('backMap')].every(b=>{
                    const r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
                  })
                }""",pct),(w,h,pct)
            if w==390:p.screenshot(path='/tmp/prefs44.jpg')
        p.set_viewport_size(dict(width=390,height=658))
        p.tap('#backMap')
        p.tap('#openShop')
        p.get_by_text('Открыть бесплатно',exact=True).tap()
        p.wait_for_function('()=>s.lantern.points===10&&!busy')
        def tab(name):p.locator('#marketTabs').get_by_text(name,exact=True).tap()
        tab('Пропуск')
        p.get_by_text('Забрать',exact=True).tap()
        p.wait_for_function('()=>s.lantern.claimed.length===1&&!busy')
        tab('Колесо')
        p.get_by_text('Крутить бесплатно',exact=True).tap()
        p.wait_for_function('()=>s.lantern.points===15&&!busy')
        p.wait_for_timeout(1500)
        p.screenshot(path='/tmp/wheel44.jpg')
        p.reload()
        p.wait_for_function('()=>s?.lantern?.points===15')
        p.tap('#atelier')
        tab('Колесо')
        assert not p.get_by_text('Крутить бесплатно',exact=True).count()
        p.evaluate("""()=>{
          window.pay=[];window.cancelBuy=true;
          shopApi={purchase:async({id})=>{if(cancelBuy)throw Error();pay.push({productID:id});return pay.at(-1)},getPurchases:async()=>pay};
          caseCatalog=[...familiars.map(a=>a[0]),lanternPass].map(id=>({id,price:'39 YAN'}));
        }""")
        tab('Спутники')
        p.screenshot(path='/tmp/pets44.jpg')
        buy=p.get_by_text('Купить · 39 YAN',exact=True).first
        buy.tap()
        assert p.evaluate('!ownedCases.size')
        p.evaluate('window.cancelBuy=false')
        buy.tap()
        p.wait_for_function("()=>ownedCases.has('purr_owl')")
        p.get_by_text('Надеть',exact=True).first.tap()
        assert p.evaluate("lightChoice('pet')[0]==='purr_owl'")
        p.tap('#atelier')
        tab('Пропуск')
        buy.tap()
        p.wait_for_function("()=>ownedCases.has(lanternPass)")
        p.screenshot(path='/tmp/pass44.jpg')
        p.locator('.passGrid').get_by_text('Надеть',exact=True).first.tap()
        assert p.evaluate("lightChoice('trail')[0]==='amber'&&!unlocked(goldTrack[1])&&pay.length===2")
        p.evaluate("ownedCases.clear()")
        assert p.evaluate("!lightChoice('trail')&&!lightChoice('pet')")
        p.evaluate("async()=>{ownedCases=confirmedGoods(await shopApi.getPurchases())}")
        assert p.evaluate("lightChoice('trail')&&lightChoice('pet')&&s.lantern.claimed.length===1")
        assert not errors,errors
        print('Sticky tabs, daily wheel, free claim and mocked cosmetic pass/companions OK')
        br.close();http.shutdown()

if __name__=='__main__':run()
