"""Rebuild browser sprites from PURR_Resource_Pack.zip."""
import json, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from server import WEAPONS, ARMORS, ACCESSORIES

def build(source):
    with zipfile.ZipFile(source) as z:
        def svg(name):
            data=z.read(name+'.svg').decode()
            ET.fromstring(data)
            return data
        motion={}
        out=Path(__file__).with_name('ember')
        for action in ['idle','walk','attack']:
            frames=[]
            for frame in range(8):
                variants=set()
                for path in range(1,11):
                    for stage in range(1,5):
                        g=ET.fromstring(svg(f'characters/path_{path}/stage_{stage}/{action}_{frame}'))[1]
                        variants.add((g.get('transform'),g[0].get('d'),g[2].get('d')))
                assert len(variants)==1
                frames.append(variants.pop())
            motion[action]=frames
        (out/'motions.js').write_text('const motions='+json.dumps(motion)+';')
        for cue in ['attack','heal','loot','portal','step','click']:
            (out/(cue+'.wav')).write_bytes(z.read('audio/'+cue+'.wav'))
        data={}
        for slot,names in [('weapon',WEAPONS),('armor',ARMORS),('accessory',ACCESSORIES)]:
            for i,name in enumerate(names,1):
                data[name]=svg(f'equipment/{slot}_{i:03d}')
        for i in range(1,17):
            data[f'boss{i}']=svg(f'bosses/boss_{i:02d}')
        for i in range(1,11):
            for j in range(1,5):
                data[f'cat{i}-{j}']=svg(f'characters/path_{i}/stage_{j}/idle_0')
        for i in range(1,9):
            for j in range(8):
                data[f'fx{i}-{j}']=svg(f'vfx/effect_{i}/frame_{j}')
    sprites=list(dict.fromkeys(data.values()))
    ids={k:sprites.index(v) for k,v in data.items()}
    Path(__file__).with_name('pack.js').write_text('const sprites='+json.dumps(sprites)+';\nconst atlas='+json.dumps(ids,ensure_ascii=False)+';\n')

if __name__=='__main__':build(sys.argv[1])
