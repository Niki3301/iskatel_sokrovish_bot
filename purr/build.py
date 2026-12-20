"""Produce a self-contained client archive. The API stays on Render."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
import json, re

ROOT=Path(__file__).resolve().parent
ASSETS={'ember/living.js':'text/javascript; charset=utf-8','ember/strides.webp':'image/webp','ember/frontier.js':'text/javascript; charset=utf-8','ember/wild.js':'text/javascript; charset=utf-8','ember/wild.css':'text/css; charset=utf-8','ember/hud.css':'text/css; charset=utf-8','ember/store.js':'text/javascript; charset=utf-8','ember/moon.js':'text/javascript; charset=utf-8','ember/moon.css':'text/css; charset=utf-8','ember/world.json':'application/json','ember/beasts.webp':'image/webp','ember/villagers.webp':'image/webp','ember/realm.js':'text/javascript; charset=utf-8','ember/realm.css':'text/css; charset=utf-8','ember/cast.js':'text/javascript; charset=utf-8','ember/episode.js':'text/javascript; charset=utf-8',
        'ember/episode.css':'text/css; charset=utf-8','ember/portraits.webp':'image/webp'}
ASSETS.update({'ember/'+n+'.wav':'audio/wav' for n in ('attack','heal','loot','portal','step','click')})
ASSETS.update({'ember/'+n+'.webp':'image/webp' for n in ('actors','hero','scenery','monsters')})
ASSETS.update({'ember/'+n+'.js':'text/javascript; charset=utf-8' for n in ('motions','inbetweens','art')})
ASSETS.update({'ember/biomes.webp':'image/webp','ember/meadow.webp':'image/webp','ember/gilded.webp':'image/webp',
               'ember/dawn.css':'text/css; charset=utf-8','ember/dawn.js':'text/javascript; charset=utf-8',
               'ember/score.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/hearth.js':'text/javascript; charset=utf-8','ember/hunt.js':'text/javascript; charset=utf-8','ember/hunt.css':'text/css; charset=utf-8','ember/familiars.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/fireflies.js':'text/javascript; charset=utf-8','ember/fireflies.css':'text/css; charset=utf-8'})
ASSETS.update({'ember/touch.css':'text/css; charset=utf-8','ember/touch.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/stack.js':'text/javascript; charset=utf-8','ember/stack.css':'text/css; charset=utf-8',
               'ember/campfire_loop.webp':'image/webp','ember/portal_loop.webp':'image/webp',
               'ember/memory_fragment.wav':'audio/wav','ember/rare_drop.wav':'audio/wav'})
ASSETS.update({'ember/'+n+'.js':'text/javascript; charset=utf-8' for n in
               ('evolution','hd_hero','hd_a','hd_b','hd_c','hd_d','hd_environment','hd_ui','hd_sounds')})

ASSETS.update({'ember/'+n+'.js':'text/javascript; charset=utf-8' for n in
               ('ranges','stage','hd_cast','hd_motion_a','hd_motion_b','hd_motion_c','hd_motion_d')})
ASSETS['ember/stage.css']='text/css; charset=utf-8'
ASSETS['ember/badges.css']='text/css; charset=utf-8'

ASSETS.update({'ember/lineage.js':'text/javascript; charset=utf-8','ember/hd_forms.js':'text/javascript; charset=utf-8','ember/lineage.css':'text/css; charset=utf-8'})
ASSETS.update({'ember/'+n+'.js':'text/javascript; charset=utf-8' for n in ('shores','coast','hd_coast')})
ASSETS['ember/coast.css']='text/css; charset=utf-8'
ASSETS['ember/landscape-ui.css']='text/css; charset=utf-8'
ASSETS['ember/routes79.js']='text/javascript; charset=utf-8'
ASSETS['ember/wilderness110.js']='text/javascript; charset=utf-8'
ASSETS.update({'ember/wilderness160.js':'text/javascript; charset=utf-8','ember/slate160.webp':'image/webp','ember/cliffs160.webp':'image/webp','ember/wolf160.webp':'image/webp'})
ASSETS['ember/arch110.js']='text/javascript; charset=utf-8'
ASSETS['ember/ward120.js']='text/javascript; charset=utf-8'
ASSETS.update({'ember/arch-weapon.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/clan87.js':'text/javascript; charset=utf-8','ember/contracts87.js':'text/javascript; charset=utf-8','ember/rain-expedition.js':'text/javascript; charset=utf-8','ember/rain.js':'text/javascript; charset=utf-8','ember/rain-map.js':'text/javascript; charset=utf-8','ember/rain.css':'text/css; charset=utf-8'})
ASSETS.update({'ember/arena.js':'text/javascript; charset=utf-8','ember/arena.css':'text/css; charset=utf-8'})
ASSETS.update({'ember/spectate89.js':'text/javascript; charset=utf-8','ember/trials89.js':'text/javascript; charset=utf-8','ember/replay89.js':'text/javascript; charset=utf-8','ember/team88.js':'text/javascript; charset=utf-8','ember/dojo-art.js':'text/javascript; charset=utf-8','ember/dojo.js':'text/javascript; charset=utf-8','ember/dojo.css':'text/css; charset=utf-8'})
ASSETS['ember/fellowship.js']='text/javascript; charset=utf-8'
ASSETS.update({'ember/raid.css':'text/css; charset=utf-8','ember/raid.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/inventory.css':'text/css; charset=utf-8','ember/inventory.js':'text/javascript; charset=utf-8'})
ASSETS.update({'ember/dispatch140-ui.js':'text/javascript; charset=utf-8','ember/dispatch140.css':'text/css; charset=utf-8','ember/zola140.webp':'image/webp'})
ASSETS.update({'ember/arch-sentry130.webp':'image/webp','ember/arch-weapon-art.js':'text/javascript; charset=utf-8','ember/arch-weapon-art.css':'text/css; charset=utf-8'})
ASSETS['ember/city-dressing120.js']='text/javascript; charset=utf-8'
ASSETS['ember/chapel111.webp']='image/webp'
ASSETS['ember/boar110.webp']='image/webp'
ASSETS['ember/liska-voice/portrait.webp']='image/webp'
ASSETS.update({f'ember/liska-voice/{mood}.wav':'audio/wav' for mood in ('watch','warn','warm')})
ASSETS.update({'ember/character-pack.js':'text/javascript; charset=utf-8',
               'ember/character-pack/manifest.json':'application/json',
               'ember/character-pack/CREDITS.txt':'text/plain; charset=utf-8'})
def character_pack_images(folder='ember/character-pack'):
    try:
        manifest=json.loads((ROOT/f'{folder}/manifest.json').read_text(encoding='utf-8'))
        if manifest.get('schema')!=1:return {}
        actors=manifest.get('actors',{})
        files={actors[role]['file'] for role in ('hero','liska','trader','mars','grom','iva') if role in actors}
        return {f'{folder}/{name}':('image/png' if name.endswith('.png') else 'image/webp')
                for name in files if re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,40}\.(png|webp)',name)
                and (ROOT/folder/name).is_file()}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}
ASSETS.update(character_pack_images())
ASSETS.update(character_pack_images('ember/fitil-prototype'))
ASSETS['ember/fitil-prototype/manifest.json']='application/json'
ASSETS.update(character_pack_images('ember/fox-and-ember'))
ASSETS['ember/fox-and-ember/manifest.json']='application/json'
ASSETS['ember/fox-and-ember/mars-portrait160.webp']='image/webp'
ASSETS['ember/understory.webp']='image/webp'
ASSETS.update({'ember/poses.js':'text/javascript; charset=utf-8','ember/lynx57.webp':'image/webp','ember/bastion57.webp':'image/webp'})
ASSETS.update({'ember/awakening.js':'text/javascript; charset=utf-8','ember/awakening.css':'text/css; charset=utf-8'})
ASSETS.update({f'ember/fauna{i}.webp':'image/webp' for i in range(3)})
ASSETS.update({'ember/'+n+'.js':'text/javascript; charset=utf-8' for n in ('landscape','wayfarers','soundscape')})
ASSETS.update({'ember/landscape581.webp':'image/webp','ember/journey581.webp':'image/webp',
               'ember/wayfarers.css':'text/css; charset=utf-8'})
# Keep the original art sources intact. Serve the embedded lossless byte streams
# directly, without shipping large JS literals to the JS parser on every launch.
import base64
from functools import lru_cache
LEGACY={f:ASSETS.pop(f) for f in list(ASSETS) if (f.startswith('ember/hd_') and f!='ember/hd_sounds.js') or f=='ember/inbetweens.js'}
ATLAS={f[:-3]+'.webp':f for f in LEGACY if f.startswith('ember/hd_')}
ATLAS.update({'ember/mid_'+key+'.webp':'ember/inbetweens.js' for key in ('hero','strides','felines')})
ASSETS.update(dict.fromkeys(ATLAS,'image/webp'))

@lru_cache(maxsize=4)
def atlas_bytes(f):
    data=(ROOT/ATLAS[f]).read_text()
    if f.startswith('ember/mid_'):
        data=data.split('halfFrames.'+Path(f).stem[4:]+'=',1)[1]
    raw=base64.b64decode(re.search(r'data:image/webp;base64,([A-Za-z0-9+/=]+)',data)[1],validate=True)
    if raw[:4]!=b'RIFF' or raw[8:12]!=b'WEBP':raise ValueError(f)
    return raw

def add_asset(z,f):
    if f in ATLAS:z.writestr(f,atlas_bytes(f))
    else:z.write(ROOT/f,f)

def ember_pack():
    out=BytesIO()
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for f in [*ASSETS,'pack.js','ember/README.md']:add_asset(z,f)
    return out.getvalue()

def promo_pack():
    out=BytesIO()
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for f in ('cover.png','icon.png','description.txt','combat.jpg','world.jpg','defense.jpg','dialogue.jpg','moon.jpg'):
            z.write(ROOT/'promo'/f,f)
    return out.getvalue()

def yandex():
    out=BytesIO()
    html=(ROOT/'index.html').read_text().replace('<html lang="ru">','<html lang="ru" data-platform="ya">')
    import json, server
    hero=server.migrate(server.fresh())
    hero.update(public_id='training',name='Искорка',wild_at=0)
    for i,m in enumerate(hero['pack']):m['id']='practice'+str(i)
    html=html.replace('<script src="client.js">','<script src="practice.js"></script><script src="client.js">')
    html=html.replace('<!--platform-->','<script src="/sdk.js"></script>')
    html=html.replace('<!doctype html><html','<!DOCTYPE html>\n<html',1).replace('><head>','>\n<head>\n',1).replace('</head>','\n</head>\n',1)
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        z.writestr('index.html',html)
        z.writestr('practice.js','const practiceWorld='+json.dumps(json.loads((ROOT/'ember/world.json').read_text()))+';const practiceHero='+json.dumps(hero)+';\n'+(ROOT/'practice.js').read_text())
        for f in ('client.js','pack.js','ui.js','ui.css','engine.js',*ASSETS):add_asset(z,f)
    return out.getvalue()

if __name__=='__main__':Path('PURR-Yandex.zip').write_bytes(yandex())
