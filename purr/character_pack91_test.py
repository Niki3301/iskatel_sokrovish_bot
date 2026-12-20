"""Run from extracted review or checkout; verify cosmetic-only changes on mobile."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

TRACE="""() => {
 const draw=CanvasRenderingContext2D.prototype.drawImage;
 window.characterFrames=[];
 CanvasRenderingContext2D.prototype.drawImage=function(img,...a){
   if(this.canvas.id==='world'&&(img?.src?.includes('/character-pack/')||img?.src?.includes('/fitil-prototype/')||img?.src?.includes('/fox-and-ember/'))&&!window.characterFrames.some(f=>f[0]===img.src&&f[1]===a[0]&&f[2]===a[1]))
     window.characterFrames.push([img.src,a[0],a[1]]);
   return draw.call(this,img,...a);
 };
 localStorage.setItem('purr.quality','low');
 if(localStorage.getItem('purr.characters')===null)localStorage.setItem('purr.characters','test');
}"""

def run(extract):
    extract=Path(extract)
    env=os.environ.copy()
    for key in ('DATABASE_URL','PURR_SAVE_KEY','PURR_YA_SECRET','PURR_YANDEX_ORIGIN'):env.pop(key,None)
    proc=subprocess.Popen([sys.executable,'review.py','--port','0'],cwd=extract,env=env,stdout=subprocess.PIPE,text=True)
    try:
        url=proc.stdout.readline().split()[1]
        assert json.load(urlopen(url+'healthz',timeout=8))['version']=='1.6.0-preview.1'
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
            def phone(reduced='no-preference'):
                p=b.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion=reduced)
                p.add_init_script("("+TRACE+")()")
                return p
            def boot(p):
                p.goto(url)
                button=p.get_by_role('button',name='Мне есть 18, войти')
                if button.is_visible():button.tap()
                p.wait_for_function('()=>started&&!!s',timeout=30000)
            p=phone()
            errors=[];acts=[];outs=[]
            p.on('pageerror',lambda e:errors.append(str(e)))
            def watch(r):
                if r.method=='POST' and r.url.endswith('/act'):acts.append(r.url)
                if r.url.startswith(('http:', 'https:')) and not r.url.startswith(url):outs.append(r.url)
            p.on('request',watch)
            boot(p)
            p.locator('#testSpritesBadge').wait_for()
            p.wait_for_function("()=>characterFrames.some(f=>f[0].endsWith('/fitil.png'))")
            p.locator('#route button').first.click()
            p.wait_for_function("()=>s.x===2&&s.y===1&&!busy")
            p.wait_for_function("()=>characterFrames.filter(f=>f[0].endsWith('/fitil.png')).length>1")
            p.wait_for_function("()=>characterFrames.some(f=>f[0].endsWith('/liska.png'))")
            p.get_by_text('Помочь Лиске',exact=True).click()
            p.wait_for_function("()=>s.quest==='help'&&!busy")
            whole="()=>[s.public_id,s.x,s.y,s.quest,s.hp,s.coins,s.weapon]"
            before=p.evaluate(whole); n=len(acts)
            p.set_viewport_size({'width':690,'height':360})
            p.locator('#openPrefs').click()
            p.locator('#characterLook').select_option('classic')
            p.locator('#testSpritesBadge').wait_for(state='hidden')
            assert p.evaluate(whole)==before and len(acts)==n
            p.reload(wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s')
            assert p.locator('#characterLook').input_value()=='classic'
            assert p.evaluate(whole)==before
            # Substitute only the data pack. No game code or state changed.
            manifest=json.loads((extract/'ember/character-pack/manifest.json').read_text())
            manifest['actors']['hero']=manifest['actors']['trader']
            p.route('**/character-pack/manifest.json',lambda r:r.fulfill(json=manifest))
            p.locator('#openPrefs').click()
            p.locator('#characterLook').select_option('test')
            p.locator('#testSpritesBadge').wait_for()
            p.wait_for_function("()=>characterFrames.some(f=>f[0].endsWith('/raccoon.png'))")
            assert p.evaluate(whole)==before
            assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
            assert not errors,errors
            assert not outs,outs
            p.locator('#characterLook').select_option('vector')
            p.get_by_text('Векторный прототип',exact=True).wait_for()
            p.wait_for_function("()=>characterFrames.some(f=>f[0].includes('/fitil-prototype/fitil.png'))")
            assert p.evaluate(whole)==before
            p.reload(wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s')
            p.get_by_text('Векторный прототип',exact=True).wait_for()
            assert p.evaluate(whole)==before
            p.locator('#openPrefs').click()
            p.locator('#characterLook').select_option('classic')
            p.locator('#testSpritesBadge').wait_for(state='hidden')
            assert p.evaluate(whole)==before
            p.locator('#characterLook').select_option('painted')
            p.get_by_text('Рисованный пак · тест',exact=True).wait_for()
            p.wait_for_function("()=>['fitil','liska'].every(role=>characterFrames.some(f=>f[0].endsWith('/fox-and-ember/'+role+'.png')))")
            assert p.evaluate(whole)==before
            p.reload(wait_until='domcontentloaded')
            p.wait_for_function('()=>started&&!!s')
            p.get_by_text('Рисованный пак · тест',exact=True).wait_for()
            assert p.evaluate(whole)==before
            moving=phone()
            moving.add_init_script("localStorage.setItem('purr.characters','painted')")
            boot(moving)
            moving.wait_for_function("()=>characterFrames.some(f=>f[0].includes('/fox-and-ember/fitil.png'))")
            moving.locator('#route button').first.click()
            moving.wait_for_function("()=>s.x===2&&s.y===1&&!busy")
            moving.wait_for_function("()=>characterFrames.filter(f=>f[0].includes('/fox-and-ember/fitil.png')).length>=2")
            if shot:=os.environ.get('PURR_ART_SCREENSHOT'):
                moving.screenshot(path=shot)
            assert not errors,errors
            missing=phone('reduce')
            missing.route('**/character-pack/manifest.json',lambda r:r.fulfill(status=404))
            boot(missing)
            missing.wait_for_function("()=>$('testSpritesNotice').textContent.includes('не загрузился')")
            assert not missing.locator('#testSpritesBadge').is_visible()
            assert missing.locator('#route button').first.is_visible()
            b.close()
    finally:
        proc.terminate();proc.wait(timeout=10)
    print('Mobile game: Fitil and Liska rendered, walk animated, quest saved across classic/reload/raccoon swap, vector and painted packs active and persistent; both painted actors drawn and Fitil walks; missing pack safe.')

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else '.')
