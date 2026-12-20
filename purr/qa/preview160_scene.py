"""Game entry, landscape controls, art delivery and old-game navigation."""
import os, sys, tempfile
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import review_age110
from http.server import ThreadingHTTPServer
import server

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 server.DB=Path(tmp)/'test.sqlite'
 http=ThreadingHTTPServer(('127.0.0.1',0),review_age110.Preview18Handler)
 Thread(target=http.serve_forever,daemon=True).start()
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':844,'height':390},is_mobile=True,has_touch=True,device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.set_default_timeout(12000)
 url=f'http://127.0.0.1:{http.server_port}'
 try:
  assert page.request.get(url+'/ember/slate160.webp').headers['content-type']=='image/webp'
  page.goto(url)
  page.locator('button[type=submit]').first.tap()
  page.wait_for_function('()=>started&&stone160Ready&&points.length>0&&typeof realm!=="undefined"&&!!realm')
  page.wait_for_timeout(1200)
  page.screenshot(path='/tmp/PURR-160-landscape.png')
  assert page.evaluate('()=>view160Active()&&c.clientWidth>c.clientHeight&&innerWidth>=document.documentElement.scrollWidth')
  page.locator('#pathsOpen79').tap()
  page.locator('#path79 [data-path79="story"]').tap()
  page.wait_for_function('()=>s.x===2&&s.y===1&&!target&&s.quest==="new"')
  talk=page.locator('#dialogue[data-actor="0"]')
  talk.locator('.liska-expression canvas').wait_for(state='visible')
  assert page.locator('#avatar .listener160').is_visible()
  assert not page.locator('#pathsOpen79').is_visible()
  assert page.evaluate('()=>fireside160()&&hearthFocus160()>.95')
  first=talk.locator('p').inner_text()
  page.screenshot(path='/tmp/PURR-1.6-Костёр-горизонтально.png')
  talk.locator('div button').first.tap()
  assert talk.locator('p').inner_text()!=first
  page.set_viewport_size({'width':390,'height':844})
  page.wait_for_function('()=>c.clientHeight>c.clientWidth')
  assert talk.is_visible()
  assert page.evaluate('()=>fireside160()&&innerWidth>=document.documentElement.scrollWidth')
  page.screenshot(path='/tmp/PURR-1.6-Костёр-вертикально.png')
  page.reload()
  page.wait_for_function('()=>started&&s.x===2&&s.y===1&&!target&&s.quest==="new"')
  for art in ('ember/cliffs160.webp','ember/wolf160.webp','ember/fox-and-ember/mars-portrait160.webp'):
   assert page.request.get(url+'/'+art).status==200,art
  # Fixture touches a temporary browser state only. It doesn't advance or save city progress.
  page.wait_for_function("()=>characterPack.hasMotion('mars',1,'talk')&&wolfReady160&&rocks160Ready")
  frames=page.evaluate("""()=>{
    const old=g.drawImage, hits=[];
    g.drawImage=function(...args){
      if(args[0]?.src?.endsWith('/mars160.webp'))hits.push(args.slice(1,3));
      return old.apply(this,args);
    };
    try{
      const fixture={...s,region:'city',x:2,y:1};s=fixture;visual={...visual,x:2,y:1};reduced=false;
      dialogue();paint();return {frames:hits,face:$('dialogue').querySelector('.portrait').style.backgroundImage};
    }finally{g.drawImage=old}
  }""")
  assert any(x==220 for x,y in frames['frames']) and 'mars-portrait160.webp' in frames['face'],frames
  assert not errors,errors
  print('18+ entry, WebP asset route, landscape HUD, touchscreen route to Liska, live portraits and follow-up reply, rotation and reload verified.')
 finally:
  b.close()
  http.shutdown();http.server_close()
