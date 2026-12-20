"""Mobile settings persist; calmer visuals do not affect turn controls or sound buses."""
import os
from smoke import sync_playwright, server, storage, tempfile, start, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'comfort150.db';host=start()
        br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion='no-preference')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        try:
            p.goto('http://127.0.0.1:'+str(host.server_port))
            p.wait_for_function('()=>started&&!!s')
            p.locator('#openPrefs').tap()
            p.locator('#motion150').select_option('calm')
            assert p.evaluate("()=>reduced&&document.documentElement.classList.contains('purr-motion-calm')")
            p.locator('#voice150').evaluate("(e)=>{e.value=0;e.dispatchEvent(new Event('input',{bubbles:true}))}")
            p.locator('#sound').tap()
            p.wait_for_function('()=>audioReady()')
            p.wait_for_function('()=>concert.voice.gain.value===0&&concert.ambience.gain.value>.1')
            assert not p.evaluate("playVoiceClip('ember/liska-voice/watch.wav')")
            old=p.evaluate('()=>[s.public_id,s.x,s.y,s.quest]')
            p.set_viewport_size({'width':690,'height':360})
            p.reload();p.wait_for_function('()=>started&&!!s')
            assert p.evaluate('()=>[s.public_id,s.x,s.y,s.quest]')==old
            p.locator('nav [data-tab="hero"]').tap()
            p.locator('#heroTabs [data-pane="prefsPane"]').tap()
            assert p.locator('#motion150').input_value()=='calm' and p.locator('#voice150').input_value()=='0'
            p.locator('#motion150').select_option('device')
            p.wait_for_function("()=>!reduced&&!document.documentElement.classList.contains('purr-motion-calm')")
            p.emulate_media(reduced_motion='reduce')
            p.wait_for_function("()=>reduced&&document.documentElement.classList.contains('purr-motion-calm')")
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert not errors,errors
            print('Motion preference and NPC volume survive rotation/reload; live OS motion change handled; ambient bus remains audible with zero voice.')
        finally:
            br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
