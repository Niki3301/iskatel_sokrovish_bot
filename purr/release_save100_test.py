"""Generate real 0.90 progression, then load the same cookie/SQLite save in the candidate."""
import os, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

LAUNCH="""
import sys
import server
from http.server import ThreadingHTTPServer
with ThreadingHTTPServer(('127.0.0.1',0),server.Handler) as http:
 print(f'http://127.0.0.1:{http.server_port}',flush=True)
 http.serve_forever()
"""

def run(reference):
    root=Path(__file__).resolve().parent
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        env={k:v for k,v in os.environ.items() if k not in ('DATABASE_URL','PURR_SAVE_KEY','PURR_YA_SECRET','RENDER')}
        env['PURR_DB_PATH']=str(Path(tmp)/'test.db')
        br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        whole='()=>[s.public_id,s.x,s.y,s.quest,s.hp,s.coins,s.weapon,s.companion]'
        before=None
        for location in (reference,root):
            proc=subprocess.Popen([sys.executable,'-c',LAUNCH],env=env,cwd=location,stdout=subprocess.PIPE,text=True)
            try:
                url=proc.stdout.readline().strip()
                p.goto(url)
                p.wait_for_function('()=>started&&!!s')
                if before is None:
                    assert p.request.get(url+'/healthz').json()['version']=='0.90.0'
                    p.locator('#route button').first.tap()
                    p.wait_for_function('()=>s.x===2&&s.y===1&&!busy')
                    p.get_by_text('Помочь Лиске',exact=True).tap()
                    p.wait_for_function("()=>s.quest==='help'&&!busy")
                    before=p.evaluate(whole)
                else:
                    assert p.evaluate(whole)==before
                    p.locator('#openPrefs').tap()
                    p.locator('#characterLook').select_option('painted')
                    p.get_by_text('Рисованный пак · тест',exact=True).wait_for()
                    p.reload()
                    p.wait_for_function('()=>started&&!!s')
                    assert p.evaluate(whole)==before
                    assert p.locator('#characterLook').input_value()=='painted'
            finally:
                proc.terminate();proc.wait(timeout=10)
        assert not errors,errors
        br.close()
    print('Real 0.90 gameplay save opens in the candidate; same identity, position, quest, HP, wallet, gear and companion after reload.')

if __name__=='__main__':run(Path(sys.argv[1]).resolve())
