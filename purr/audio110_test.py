"""Real mobile game entry; instrument AudioContext only to count decoded sample starts."""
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
        p.add_init_script("""Object.defineProperty(document,'hidden',{get:()=>window.testHidden===true});
            window.bufferStarts=0;
            const source=AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start=function(...args){
                if(args.length===0)++window.bufferStarts;
                return source.apply(this,args)
            };
        """)
        try:
            p.goto(url)
            p.wait_for_function('()=>started')
            assert p.evaluate('audio===null&&!soundOn')
            p.locator('#sound').tap()
            p.wait_for_function("()=>audioReady()&&concert.step>0")
            p.wait_for_function("async()=>!!await soundBuffer('step')")
            steps=p.evaluate("""async()=>{
              const before=bufferStarts;
              for(let i=0;i<20;i++)sample('step');
              await Promise.resolve();
              return bufferStarts-before;
            }""")
            assert steps==1,steps
            p.evaluate("""()=>{window.testHidden=true;document.dispatchEvent(new Event('visibilitychange'))}""")
            p.wait_for_function("()=>audio.state==='suspended'&&!audioReady()")
            assert p.evaluate("audioSources.size===0&&soundOn&&$('sound').dataset.audio==='waiting'")
            p.evaluate("""()=>{window.testHidden=false;document.dispatchEvent(new Event('visibilitychange'))}""")
            p.wait_for_function("()=>audioReady()&&$('sound').dataset.audio==='playing'")
            # Exercise user intent changes while suspend/resume promises are all pending.
            p.evaluate("""()=>{for(let i=0;i<5;i++)$('sound').click()}""")
            p.wait_for_function("()=>!soundOn&&audio.state==='suspended'")
            assert p.locator('#sound').get_attribute('aria-pressed')=='false'
            p.locator('#sound').tap()
            p.wait_for_function("()=>audioReady()")
            p.set_viewport_size(dict(width=690,height=360))
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert p.evaluate("""async()=>{
              return await playVoiceClip('ember/portal.wav')&&!!voiceSource;
            }""")
            assert p.evaluate("""async()=>{
              const first=voiceSource;
              return await playVoiceClip('ember/portal.wav')&&first!==voiceSource;
            }""")
            p.evaluate("stopVoiceClip()")
            assert p.evaluate('voiceSource===null')
            # A stale delayed sample or voice fetch from before mute must not burst after re-enable.
            p.evaluate("""async()=>{
              const clip=await soundBuffer('step');
              const url='ember/audio-stall.wav';
              const pending=new Promise(r=>window.finishAudioDecode=()=>r(clip));
              voiceClips.set(url,pending);audioBank.set('step',pending);
              window.samplesBeforeMute=bufferStarts;sampleAt.delete('step');sample('step');
              window.staleVoice=playVoiceClip(url);
            }""")
            p.locator('#sound').tap()
            p.wait_for_function("()=>!soundOn&&audio.state==='suspended'")
            p.locator('#sound').tap()
            p.wait_for_function("()=>audioReady()")
            assert p.evaluate("""async()=>{
              finishAudioDecode();await Promise.resolve();
              return !await staleVoice&&voiceSource===null&&bufferStarts===samplesBeforeMute;
            }""")
            p.evaluate("""()=>{$('effects').value=0;$('effects').dispatchEvent(new Event('input'))}""")
            p.wait_for_function("()=>master.gain.value<.001&&concert.voice.gain.value<.001")
            assert not p.evaluate("playVoiceClip('ember/portal.wav')")
            assert not errors,errors
            print('Mobile portrait/landscape: trusted unlock, 20 step requests → 1 sample, hide/restore, rapid toggles, single voice, stale decode discarded, effects mute.')
        finally:br.close();host.shutdown();host.server_close()
if __name__=='__main__':run()
