"""Fresh mobile sees the masonry, can still walk into the City and use its map."""
from smoke import sync_playwright, server, storage, tempfile, start, os, Path

def run():
    assert not storage.URL
    with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
        server.DB=Path(tmp)/'city120.db'
        host=start()
        br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
        p=br.new_page(viewport={'width':390,'height':750},is_mobile=True,has_touch=True,reduced_motion='reduce')
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        try:
            p.goto('http://127.0.0.1:'+str(host.server_port))
            p.wait_for_function('()=>started&&!!s.rain&&!busy')
            p.locator('#rainOpen76').tap()
            p.locator('#rain76').get_by_role('button',name='Старая арка',exact=True).tap()
            p.wait_for_function('()=>s.x===12&&s.y===14&&!busy&&!target',timeout=45000)
            p.wait_for_function('()=>cityBlocks120.size>=2&&cityLabelMode120()')
            assert p.evaluate("""()=>{
                const items=[...cityBlocks120.values()];
                const ink=items[0].getContext('2d').getImageData(0,0,96,102).data;
                return new Set(items.map(a=>a.toDataURL())).size>=2&&
                ink.some((n,i)=>i%4===3&&n>240)&&ink.some((n,i)=>i%4===3&&n===0)&&
                points.some(p=>p.o.rainKey&&distanceTo(p.o)>6&&!p.rect)&&
                points.some(p=>p.o.rainKey&&distanceTo(p.o)<=6&&p.rect)&&
                solid('cradle',12,13)&&!solid('cradle',12,14);
              }""")
            p.set_viewport_size({'width':690,'height':360})
            p.locator('#rainOpen76').tap()
            p.locator('#rain76').wait_for()
            assert p.locator('#rain76').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            assert not errors,errors
            print('Painted materials cached; far labels suppressed but map points retained; both mobile layouts, same Old Arch collision.')
        finally:
            br.close();host.shutdown();host.server_close()

if __name__=='__main__':run()
