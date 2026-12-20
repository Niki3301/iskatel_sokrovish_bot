"""Measure the sound layers and their own silence on the live mobile game entry."""
import json
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
        server.DB=Path(temp)/'audio.db'
        host=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        url=f'http://127.0.0.1:{host.server_port}'
        p=br.new_page(viewport=dict(width=390,height=750),is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        try:
            with server.db() as c:
                s=server.migrate(dict(server.fresh(),x=5,y=11))
                c.execute('INSERT INTO players VALUES (?,?)',('landscape-audio',json.dumps(s)))
            p.context.add_cookies([dict(name='purr',value='landscape-audio',url=url)])
            p.goto(url)
            p.wait_for_function('()=>started')
            assert p.evaluate("audio===null&&!soundOn")
            p.locator('#sound').tap()
            p.wait_for_function("()=>audioReady()&&concert.landscape.cues.windParts>=1")
            p.evaluate("""()=>{
              window.airProbe=audio.createAnalyser();concert.ambience.connect(airProbe);
              window.airPeak=()=>{const f=new Float32Array(airProbe.fftSize);airProbe.getFloatTimeDomainData(f);return Math.max(...f.map(Math.abs))};
            }""")
            p.wait_for_function("()=>airPeak()>.0004")
            p.wait_for_function("()=>airPeak()<.0001")
            p.evaluate("navigateTo(9,12)")
            p.wait_for_function("()=>s.x===9&&s.y===12&&!busy&&!target")
            p.wait_for_function("()=>concert.landscape.target[1]>.95&&concert.landscape.cues.bells>=1")
            p.wait_for_function("()=>concert.landscape.buses.ruin.gain.value>.90&&concert.landscape.buses.outdoor.gain.value<.10")
            remaining=p.evaluate("concert.landscape.cues.bellAt-audio.currentTime")
            assert 9<remaining<=13.5,remaining
            before=p.evaluate("concert.landscape.cues.bells")
            p.set_viewport_size(dict(width=690,height=360))
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.locator('#rainOpen76').tap()
            p.locator('#rain76').get_by_role('button',name='Старая арка',exact=True).tap()
            p.wait_for_function("()=>s.x===12&&s.y===14&&!busy&&!target")
            assert p.evaluate("s.rain.quarter==='roof'&&concert.landscape.target[1]>.95")
            levels=p.evaluate("""async()=>{
              const expected=+$('ambience581').value*.0065;
              const peek=concert.ambience.gain.value;
              if(!await playVoiceClip('ember/liska-voice/watch.wav'))return [];
              await new Promise(r=>setTimeout(r,370));
              const ducked=concert.ambience.gain.value;stopVoiceClip();
              await new Promise(r=>setTimeout(r,800));
              return [peek,ducked,concert.ambience.gain.value,expected];
            }""")
            base,ducked,recovered,expected=levels
            assert .46<ducked/base<.65,(levels,'duck')
            assert abs(recovered-expected)<.025,(levels,'recover')
            assert p.evaluate("concert.landscape.cues.bells") == before
            p.evaluate("""()=>{$('ambience581').value=0;$('ambience581').dispatchEvent(new Event('input'))}""")
            p.wait_for_function("()=>concert.ambience.gain.value===0&&airPeak()===0")
            p.locator('#sound').tap()
            p.wait_for_function("()=>audio.state==='suspended'&&!soundOn")
            p.locator('#sound').tap()
            p.wait_for_function("()=>audioReady()&&concert.ambience.gain.value===0&&airPeak()===0")
            assert not errors,errors
            print(f'Mobile Cradle → chapel clue → Old Arch: outdoor signal and quiet, ruin crossfade, bell cooldown {remaining:.2f} s remaining after first, voice gain {base:.3f} → {ducked:.3f} → {recovered:.3f}, ambience zero after mute/re-entry.')
        finally:br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
