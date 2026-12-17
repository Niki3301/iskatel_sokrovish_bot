"""Check the shipped artwork and measure actual Web Audio output in Chromium."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        server.DB = Path(tmp)/'glade.db'
        http = start()
        br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p = br.new_page(viewport={'width':360, 'height':730}, has_touch=True, is_mobile=True)
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.set_default_timeout(7500)
        p.goto('http://127.0.0.1:'+str(http.server_port))
        p.wait_for_selector('.gilt #moonStart')
        assert p.evaluate("""()=>{
            const icons=[...document.querySelectorAll('nav button,#atelier,#camp,#coins')];
            const pos=icons.map(el=>getComputedStyle(el,'::before').backgroundPosition);
            return audio===null && sheet('meadow').naturalWidth>=1200 &&
              emblems.naturalWidth>=700 && new Set(pos).size===icons.length &&
              icons.every(el=>el.getBoundingClientRect().right<=innerWidth);
        }""")
        p.tap('#sound')
        p.wait_for_function("()=>concert?.step>0 && audio.state==='running'")
        p.evaluate("""()=>{
            window.probe=audio.createAnalyser();concert.music.connect(probe);
            window.peak=()=>{let arr=new Float32Array(probe.fftSize);
                probe.getFloatTimeDomainData(arr);return Math.max(...arr.map(Math.abs))};
        }""")
        p.wait_for_function('()=>peak()>.006')
        p.evaluate("pauseGame(true)")
        p.wait_for_function("()=>audio.state==='suspended'")
        beat = p.evaluate('concert.step')
        p.wait_for_timeout(425)
        assert p.evaluate('concert.step') == beat
        p.evaluate('pauseGame(false)')
        p.wait_for_function('n=>concert.step>n', arg=beat)
        p.evaluate("""()=>{
            $('music').value=0;$('music').dispatchEvent(new Event('input'));
            for(const id of ['hit','dodge','block','alert','loot','step'])concert.accent(id);
        }""")
        p.wait_for_function('()=>concert.music.gain.value<.001 && master.gain.value>.1')
        p.tap('#sound')
        p.wait_for_function("()=>!soundOn && audio.state==='suspended'")
        p.tap('#sound')
        p.wait_for_function("()=>soundOn && audio.state==='running'")
        p.tap('#sound')
        p.reload()
        p.wait_for_selector('.gilt #moonStart')
        assert p.evaluate("audio===null && $('music').value==='0'")
        assert p.evaluate("!art.has('biomes')")
        p.evaluate("()=>{sheet('biomes');return art.get('biomes').decode()}")
        assert p.evaluate("""()=>{
            const old=s.region, fingerprint=new Set();
            for(const region of zones){
                s.region=region;renderTiles();
                const pixels=terrain.getContext('2d').getImageData(1096,641,3,3).data;
                fingerprint.add(pixels.join());
            }
            s.region=old;renderTiles();
            return fingerprint.size===zones.length;
        }""")
        assert not errors, errors
        print('12 terrain grades, distinct HUD icons, audio levels, pause, mute and resume OK')
        br.close()
        http.shutdown()

if __name__=='__main__':run()
