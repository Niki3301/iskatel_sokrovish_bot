"""Play by visible highlights only, resume in the middle, cross the portal."""
from smoke import sync_playwright,start,server,storage,os,tempfile,Path,json

def test():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'echo.db'
        http=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':360,'height':640},has_touch=True,is_mobile=True)
        p.set_default_timeout(8500)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('#route button')
        with server.db() as c:
            s=json.loads(c.execute('SELECT state FROM players').fetchone()[0])
            s.update(region='forest',companion=True,x=6,y=4,sage='active')
            c.execute('UPDATE players SET state=?',(json.dumps(s),))
        p.reload()
        # Capture every visible flash, even during slow screenshots on shared runners.
        p.evaluate("""()=>{
          window.flashes=[];
          new MutationObserver(records=>{
            for(const r of records)if(r.target.matches('.notes button.lit')){
              flashes.push(r.target.textContent);break;}
          }).observe(document.querySelector('#melody'),{subtree:true,attributes:true,attributeFilter:['class']});
        }""")
        p.get_by_text('Сыграть песню Стража',exact=True).tap()
        p.wait_for_selector('.notes .lit')
        p.screenshot(path='/tmp/echo.png')
        p.wait_for_function('()=>flashes.length>=4')
        notes=p.evaluate('flashes')
        assert len(notes)==4,(notes,errors)
        p.wait_for_selector('.notes button:enabled')
        for i,n in enumerate(notes):
            p.get_by_role('button',name=n,exact=True).tap()
            p.wait_for_function(f'()=>!busy&&s.echo.step==={i+1}')
            if i==1:
                p.reload()
                p.wait_for_selector('.notes')
                assert p.evaluate('s.echo.step===2')
        p.get_by_text('Корень Ивы · мирный путь в долине',exact=True).tap()
        p.wait_for_function("()=>!busy&&s.pact==='roots'")
        p.click('#route button')
        p.wait_for_function('()=>!busy&&!walk&&s.x===8&&s.y===0')
        p.get_by_text('Войти в Долину забытых когтей',exact=True).first.tap()
        p.wait_for_function("()=>s.region==='valley'&&!busy")
        p.click('#route button')
        p.wait_for_function('()=>!busy&&!walk&&s.x===3&&s.y===2',timeout=12000)
        p.get_by_text('Показать Корень Ивы · пройти мирно').tap()
        p.wait_for_function('()=>s.safe_pass&&!busy')
        assert not errors,errors
        print('Muted melody, persisted notes, forest pact and valley passed')
        br.close();http.shutdown()

if __name__=='__main__':test()
