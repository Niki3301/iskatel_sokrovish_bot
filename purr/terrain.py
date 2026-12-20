"""Static footprint tiles shared with the renderer. Keep quest anchors open."""
import realm,frontier,ranges,continent,raincity,chapel120

geometry = realm.WORLD['geometry']
def tiles(key):
    return {(x,y) for x,y,*_ in geometry[key]}

walls = {}
for zone in realm.ZONES:
    cells = tiles('props')
    if zone != 'city':
        cells.update(tiles('grove'))
    if zone in ('city','ash'):
        cells.update(tiles('houses'))
    for edge in (-12,-9,9,12):
        for along in (-10,-7,-4,4,7,10):
            cells.update(((edge,along),(along,edge)))
    cells.update(ranges.WALLS)
    cells.update(p for p,k in continent.MAPS[zone].items() if k in continent.BLOCK)
    if zone=='cradle':
        cells.difference_update(raincity.GRID)
        cells.update(p for p,k in raincity.GRID.items() if k in '#bgjv')
    walls[zone] = cells

def blocked(zone,x,y,gate=False,water_low=False,*,chapel_lit=False):
    if chapel_lit and zone=='cradle' and (x,y)==chapel120.SIDE_GATE:
        return False
    custom=raincity.collision(zone,x,y,gate,water_low)
    return (x,y) in walls[zone] if custom is None else custom

def relocate(s,water_low=True):
    zone = s['region']
    gate=s.get('rain76',{}).get('gate',False)
    lit=chapel120.is_lit(s)
    occupied = {(m['x'],m['y']) for m in s['pack'] if m['hp']}
    # Old saves may predate flood tiles. Never leave heroes stranded in high water.
    for actor in [s,*s['pack']]:
        x,y = actor['x'],actor['y']
        if not blocked(zone,x,y,gate,water_low=water_low and actor is s,chapel_lit=lit and actor is s):
            continue
        _,u,v = min((abs(i-x)+abs(j-y),i,j) for i in range(-frontier.EDGE,frontier.EDGE+1) for j in range(-frontier.EDGE,frontier.EDGE+1)
                    if not blocked(zone,i,j,gate,water_low=water_low and actor is s,chapel_lit=lit and actor is s) and (i,j) not in occupied and (i,j)!=(s['x'],s['y']))
        actor.update(x=u,y=v)
        if actor is not s:
            actor.update(mode='roam',strike=0)
            occupied.add((u,v))
    return s

# Positions are fixed-point millitiles relative to a legacy quest anchor.
# Sweep in short segments and slide along walls, never crossing a closed corner.
def glide(s,dx,dy,water_low=False):
    if type(dx)!=int or type(dy)!=int or not 0<dx*dx+dy*dy<=1000000:
        raise ValueError()
    x=s['x']*1000+s.get('sx',0)
    y=s['y']*1000+s.get('sy',0)
    start=x,y
    lit=chapel120.is_lit(s)
    def clear(u,v):
        return max(abs(u),abs(v))<=frontier.EDGE*1000 and not blocked(s['region'],(u+500)//1000,(v+500)//1000,s.get('rain76',{}).get('gate',False),water_low,chapel_lit=lit)
    for i in range(1,21):
        u=x+dx*i//20-dx*(i-1)//20
        v=y+dy*i//20-dy*(i-1)//20
        if clear(u,y) and clear(x,v) and clear(u,v):x,y=u,v
        elif clear(u,y):x=u
        elif clear(x,v):y=v
    s.update(x=(x+500)//1000,y=(y+500)//1000,sx=(x+500)%1000-500,sy=(y+500)%1000-500)
    return int(((x-start[0])**2+(y-start[1])**2)**.5)
