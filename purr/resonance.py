"""Wave-local destructible crystals. No client damage, roll or target list."""
import realm
ELEMENTS=('fire','ice','storm')
CURSES=('Кража сил','Кровавый пир','Раскол','Зов стаи')

def setup(s,r,team,paths):
    idx=realm.ZONES.index(s['region'])
    element=s.get('element') or ELEMENTS[(idx+r['wave']-1)%3]
    empty=[p for p,d in paths.items() if 1<=d<=3 and not any((m['x'],m['y'])==p for m in team)]
    def visibility(p):
        x,y=p
        offset=x-y-s['x']+s['y']
        return (abs(offset)>=3,offset<0,-abs(x+y-s['x']-s['y']))
    xy=max(empty,key=visibility) if empty else (team[0]['x'],team[0]['y'])
    r['crystal']=dict(x=xy[0],y=xy[1],element=element,hits=0)
    for m in team:
        if m['elite']:
            m.update(curse=CURSES[idx//3],weak=ELEMENTS[idx%3])

def incoming(s,m,dmg):
    curse=m.get('curse')
    if curse==CURSES[0]:s['energy']=max(0,s['energy']-7)
    if curse==CURSES[1]:m['hp']=min(m['max'],m['hp']+4)
    if curse==CURSES[2]:dmg+=3+(3 if m.get('rage') else 0)
    if curse==CURSES[3]:
        for other in s['pack']:
            if other['hp'] and other!=m:other.update(stun=0,called=4)
        dmg+=sum(2 for other in s['pack'] if other['hp'] and other!=m)
    return dmg

def strike(s,m,damage,now):
    run=s['hunts']['run']
    if not run or not m.get('shade') or not damage:return damage
    crystal=run.get('crystal')
    if not crystal:return damage
    hit=s['wild_hit']
    # Contact in a melee builds charge, even if the player changes targets.
    crystal['hits']+=2 if hit['kind'] in ('sweep','block') else 1
    if crystal['hits']<3:return damage
    run['crystal']=None
    element=crystal['element']
    hit['burst']=dict(crystal,targets=[])
    if m.get('weak')==element:damage+=12
    damage+=dict(fire=8,ice=4,storm=6)[element]
    if element=='storm':s['energy']=min(100,s['energy']+8)
    for enemy in s['pack']:
        if not enemy['hp'] or not enemy.get('shade'):continue
        d=abs(enemy['x']-s['x'])+abs(enemy['y']-s['y'])
        if d>(6 if element=='storm' else 3):continue
        if element=='ice':enemy.update(stun=now+2.6,mode='stun',strike=0)
        if enemy is m:continue
        # The last hit stays manual or in the player's chosen auto mode.
        loss=min(enemy['hp']-1,dict(fire=14,ice=5,storm=8)[element])
        enemy['hp']-=loss
        hit['burst']['targets'].append([enemy['x'],enemy['y'],loss])
    hit['damage']=damage
    return damage
