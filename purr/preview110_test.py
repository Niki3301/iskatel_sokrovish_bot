"""Fresh mobile preview: 18+ notice, passage, animated portrait and actual decoded voice."""
import os, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def run(root):
    root=Path(root)
    env={k:v for k,v in os.environ.items() if k not in ('DATABASE_URL','PURR_YA_SECRET','PURR_SAVE_KEY')}
    proc=subprocess.Popen([sys.executable,'review.py','--port','0'],cwd=root,env=env,stdout=subprocess.PIPE,text=True)
    try:
        url=proc.stdout.readline().split()[1].rstrip('/')
        with sync_playwright() as pw:
            br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
            page=br.new_page(viewport={'width':390,'height':750},has_touch=True,is_mobile=True,reduced_motion='no-preference')
            page.add_init_script("""(()=>{
              localStorage.setItem('purr.quality','low')
              window.voices=[];window.boarFrames=[];
              const draw=CanvasRenderingContext2D.prototype.drawImage;
              CanvasRenderingContext2D.prototype.drawImage=function(img,...args){
                if(img?.src?.endsWith('/ember/boar110.webp')) window.boarFrames.push(args[0]);
                return draw.call(this,img,...args)
              };
              const start=AudioBufferSourceNode.prototype.start;
              AudioBufferSourceNode.prototype.start=function(...args){
                if(this.buffer?.duration>.99&&this.buffer.duration<1.09)window.voices.push(this.buffer.duration)
                return start.apply(this,args)
              }
            })()""")
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto(url)
            confirm=page.get_by_role('button',name='Мне есть 18, войти')
            confirm.wait_for()
            assert not page.locator('#world').count()
            assert page.request.post(url+'/state',data={}).status==403
            assert page.request.get(url+'/world').status==403
            assert page.request.get(url+'/healthz').json()['version']=='1.6.0-preview.1'
            confirm.tap()
            page.wait_for_function("()=>typeof started!=='undefined'&&started&&!!s")
            page.locator('#route button').first.tap()
            page.wait_for_function('()=>s.x===2&&s.y===1&&!busy')
            face=page.locator('#dialogue .liska-expression')
            face.wait_for()
            page.wait_for_function('()=>boarFrames.length>0')
            assert page.evaluate('''()=>
              [boarFrame110('roam',1,0,false,false),
               boarFrame110('roam',.01,0,false,false),
               boarFrame110('roam',.32,0,false,false),
               boarFrame110('roam',.61,0,false,false),
               boarFrame110('warn',1,0,false,false),
               boarFrame110('hunt',.3,.5,true,false)].join() === '0,1,2,3,4,5'
            ''')
            actual=page.locator('#dialogue').get_by_role('button',name='Прослушать реплику')
            actual.tap()
            page.wait_for_function('()=>voices.length===1')
            page.wait_for_function("()=>$('dialogue').dataset.speaking==='true'")
            assert 'portrait.webp' in face.evaluate('e=>getComputedStyle(e).backgroundImage')
            page.get_by_text('Помочь Лиске',exact=True).tap()
            page.wait_for_function("()=>s.quest==='help'&&!busy")
            page.wait_for_function("()=>document.querySelector('.liska-expression').dataset.face==='warm'")
            page.wait_for_function('()=>voices.length===2')
            before=page.evaluate('()=>[s.public_id,s.x,s.y,s.quest]')
            page.set_viewport_size({'width':690,'height':360})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.reload()
            page.wait_for_function("()=>typeof started!=='undefined'&&started&&!!s")
            assert page.evaluate('()=>[s.public_id,s.x,s.y,s.quest]')==before
            if shot:=os.environ.get('PURR110_PORTRAIT_SHOT'):
                page.set_viewport_size({'width':390,'height':750});page.screenshot(path=shot)
            assert not errors,errors
            br.close()
    finally:
        proc.terminate();proc.wait(timeout=10)
    print('18+ notice and API gate in local preview; old progress preserved on reload; decoded Liska clips actually started and expression changed; phone portrait/landscape fit.')

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else '.')
