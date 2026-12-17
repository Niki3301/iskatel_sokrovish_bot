"""Outer wilderness. Generate navigation and client data from exactly the same grid."""
import json, math, random
from pathlib import Path
import realm

EDGE=52
BLOCK='~rmtw#'
def build(z):
    i=realm.ZONES.index(z)
    rng=random.Random('shore56-'+z)
    grid={}
    for y in range(-EDGE,EDGE+1):
        for x in range(-EDGE,EDGE+1):
            if max(abs(x),abs(y))<=21:continue
            angle=math.atan2(y,x)
            radius=53+3*math.sin(5*angle+i)+4*math.cos(3*angle-i*1.7)+2*math.cos(9*angle+i)
            k='~' if math.hypot(x,y)>radius else '.'
            if k=='.' and rng.random()<.062:k=rng.choice('ttttm')
            if abs(y)<=1 or abs(x)<=1:k='-' if max(abs(x),abs(y))<=43 else k
            grid[x,y]=k
    # A two-cell stream, with two crossings and a waterfall.
    def river(y):return 27+round(2*math.sin((y+i)/6))
    for y in range(-EDGE,EDGE+1):
        for x in range(river(y),river(y)+2):
            if grid[x,y]!='~':grid[x,y]='=' if y in (0,1,16,17,-16,-15) else 'r'
    grid[river(-22),-22]='w'
    for cx,cy in ((36,0),(0,36)):
        for y in range(cy-6,cy+7):
            for x in range(cx-6,cx+7):
                if (x,y) in grid:grid[x,y]='-' if x==cx or y==cy else '.'
        for dx,dy in ((-3,-3),(3,3)):
            # An open doorway in the southern wall. Roof lifts at the door.
            for a in range(-2,3):
                for b in range(-2,3):
                    grid[cx+dx+a,cy+dy+b]='#' if max(abs(a),abs(b))==2 else 'i'
            grid[cx+dx,cy+dy]='h'
            grid[cx+dx,cy+dy+2]='d'
        grid[cx-4,cy+4]='t'
        grid[cx+4,cy-4]='f'
    for x in range(-41,-29):
        for y in range(-5,6):grid[x,y]='m' if y else 'c'
    grid[-30,0]='a';grid[-37,0]='s'
    for x in range(-3,4):
        for y in range(-42,-30):grid[x,y]='m' if x else 'c'
    grid[0,-31]='a';grid[0,-38]='s'
    # Remove isolated walkable pockets, e.g. sandbars beyond the river.
    queue=[(0,0)];seen=set(queue)
    for x,y in queue:
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if max(map(abs,p))>EDGE or p in seen or grid.get(p,'.') in BLOCK:continue
            queue.append(p);seen.add(p)
    for p,k in grid.items():
        if k not in BLOCK and p not in seen:grid[p]='~'
    return grid

MAPS={z:build(z) for z in realm.ZONES}
def export():
    rows={z:[''.join(grid.get((x,y),' ') for x in range(-EDGE,EDGE+1)) for y in range(-EDGE,EDGE+1)] for z,grid in MAPS.items()}
    return 'const shores56='+json.dumps(rows,separators=(',',':'))+';\n'

def reveal(s):
    z=s['region'];x,y=s['x'],s['y']
    area=s.setdefault('chart',{}).setdefault(z,dict(seen=[],found=[]))
    for a,b in ((0,0),(5,0),(-5,0),(0,5),(0,-5)):
        n=(y+b+60)//8*16+(x+a+60)//8
        if n not in area['seen']:area['seen'].append(n)

def arrive(s):
    reveal(s)
    if not s['hp'] or s['hunts']['run']:return
    z=s['region'];x,y=s['x'],s['y'];k=MAPS[z].get((x,y))
    if k not in ('h','s','f'):return
    found=s['chart'][z]['found'];point=[x,y]
    if point in found:return
    found.append(point)
    if k=='h':
        s['village']['supplies']+=3
        text='Дом проводника · +3 припаса. За скалами на западе и севере есть ходы.'
    elif k=='s':
        s['bell']['dust']+=12
        text='Тайник за каменной завесой · +12 пыли'
    else:
        s['coins']+=8
        text='Мельница · +8 монет'
    s['xp']+=10
    realm.note(s,'explore',z,text+' · +10 опыта',dict(x=x,y=y),xp=10)

if __name__=='__main__':Path('ember/shores.js').write_text(export())
