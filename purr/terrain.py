"""Static footprint tiles shared with the renderer. Keep quest anchors open."""
import realm,frontier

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
    walls[zone] = cells

def blocked(zone,x,y):
    return (x,y) in walls[zone]

def relocate(s):
    zone = s['region']
    occupied = {(m['x'],m['y']) for m in s['pack'] if m['hp']}
    for actor in [s,*s['pack']]:
        x,y = actor['x'],actor['y']
        if not blocked(zone,x,y):
            continue
        _,u,v = min((abs(i-x)+abs(j-y),i,j) for i in range(-frontier.EDGE,frontier.EDGE+1) for j in range(-frontier.EDGE,frontier.EDGE+1)
                    if not blocked(zone,i,j) and (i,j) not in occupied and (i,j)!=(s['x'],s['y']))
        actor.update(x=u,y=v)
        if actor is not s:
            actor.update(mode='roam',strike=0)
            occupied.add((u,v))
    return s
