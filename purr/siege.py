"""Settlement defense. Progress only on active patrol ticks, never offline."""
import realm,hearth

def init(s):
    s.setdefault('watch',dict(steps=0,serial=0,wins=0,raid=None,report=''))

def start(s):
    w=s['watch']
    if w['raid'] or s['hunts']['run'] or s.get('first_night')=='danger':return
    w['steps']+=1
    if w['steps']<(55 if w['serial'] else 16):return
    # Once discovered, the outpost alternates with the original camp.
    point=hearth.site(s['region']) if w['serial']%2 and s['region'] in s['village']['choices'] else (0,0)
    candidates=sorted((m for m in s['pack'] if m['hp'] and 'den' not in m and 'species' not in m and not m.get('opener') and not m.get('elite')),
                      key=lambda m:abs(m['x']-point[0])+abs(m['y']-point[1]))
    count=min(4,2+w['wins']//2)
    if len(candidates)<count:return
    w.update(steps=0,serial=w['serial']+1,raid=dict(zone=s['region'],point=list(point),wall=12,
        ids=[m['id'] for m in candidates[:count]],helped=False,beat=0,foe=None))
    w['report']=('Налёт на заставу!' if any(point) else 'Налёт на костёр!')+' Белый волк держит оборону.'
    realm.note(s,'siege','Дозор',w['report'],wave=w['serial'])

def finish(s,won):
    w=s['watch'];r=w['raid']
    if won:
        w['wins']+=1
        s['village']['supplies']+=4
        s['xp']+=18;s['reputation']+=1
        w['report']=('Застава спасена' if any(r.get('point',[])) else 'Костёр спасён')+' · +4 припаса, +18 опыта, +1 репутация'
    else:
        w['report']='Дозор отступил. Жители оставили заставу.'
        z=r['zone'];s['renown'][z]=max(-10,s['renown'].get(z,0)-1)
    w['raid']=None
    realm.note(s,'siege_end','Дозор',w['report'],dict(zone=r['zone']),won=won,reinforced=r['helped'])

def reinforce(s,a):
    w=s['watch'];r=w['raid']
    if (not r or r['helped'] or a.get('serial')!=w['serial'] or not s['hp'] or s['hunts']['run']
        or s['region']!=r['zone'] or not realm.near(s,*r.get('point',(0,0))) or s['echo'] or s['embers']['lane'] is not None or s['bell']['battle']):raise ValueError()
    realm.spend(s['village'],'supplies',2)
    r.update(helped=True,wall=r['wall']+6)
    w['report']='Частокол укреплён. Белый волк бьёт сильнее.'
    realm.note(s,'defense','Дозор',w['report'],supplies=-2)

def fight(s,m,now):
    r=s['watch']['raid']
    ram=m.get('breed')==1 and not r['helped'] and r['beat']%3==2
    r.update(foe=m['id'],beat=r['beat']+1,wall=max(0,r['wall']-1-int(ram)))
    support=realm.ZONES.index(r['zone'])//2 if any(r.get('point',[])) else 0
    m['hp']=max(0,m['hp']-(9+support if r['helped'] else 2))
    m.update(mode='siege',strike=0)
    if not m['hp']:m.update(mode='gone',respawn=now+55)
    if not r['wall']:finish(s,False)

def check(s):
    r=s['watch']['raid']
    if not r or s['hunts']['run']:return
    if s['region']!=r['zone']:finish(s,False)
    elif not any(m['id'] in r['ids'] and m['hp'] for m in s['pack']):finish(s,True)
