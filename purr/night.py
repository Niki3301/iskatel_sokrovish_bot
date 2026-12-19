"""First memory and attack patterns for active patrol encounters."""
import time
import realm,awakening

def begin(s):
    # Only for a newly inserted profile. Never start the encounter on migration.
    m=s['pack'][-1]
    m.update(name='Пепельная тень',opener=True,x=0,y=-1,slot=11,hp=34,max=34,
             mode='warn',pattern='bite',strike=time.time()+4)
    s['first_night']='danger'

def active(s):
    return s.get('first_night')=='danger' and s['region']=='cradle' and not (s['x'] or s['y'])

def resolve(s,result):
    if s.get('first_night')!='danger':return
    s['first_night']=result
    text={'flee':'Лиска отогнала тень. На земле осталась бирка.',
          'ward':'Искры отпугнули тень. В золе мелькнуло имя.',
          'kill':'Из пепла выпала бирка. На ней след твоих зубов.',
          'spare':'Тень узнала тебя и оставила бирку у огня.',
          'fall':'Лиска вытащила тебя из огня. Кто звал тебя по имени?'}[result]
    if result in ('kill','spare'):text+=' Бирка даёт +2 к урону по диким зверям.'
    if result=='spare':s['ties']['0']=s['ties'].get('0',0)+1
    realm.note(s,'first_night','Лиска',text,{},outcome=result)

def threat(s):
    return min(4,realm.ZONES.index(s['region'])//3+min(2,s['xp']//240)+s.get('pursuit',0)//3)

def prepare(s,m,now):
    level=threat(s)
    m['pattern']='bite'
    if m.get('elite'):
        m['pattern']=('ram','howl','rip')[m.get('roar',0)%3]
        m['roar']=m.get('roar',0)+1
    elif m.get('opener'):
        if m['hp']<=17:m['pattern']='despair'
    elif 'breed' in m:m['pattern']=awakening.SPECIES[m['breed']][1]
    elif m['slot'] in (9,14):m['pattern']='ram'
    elif m['slot']==11:m['pattern']='howl'
    elif m['beat']%2==0:m['pattern']='rip'
    if m.get('trait') in ('ram','howl','rip'):m['pattern']=m['trait']
    m.update(mode='warn',strike=now+1.65-level*.11+(.3 if m['pattern']=='ram' else 0))
    awakening.telegraph(s,m,now)

def hurt(s,m,base,armor):
    pattern=m.get('pattern')
    if pattern=='howl' and m.get('tell'):
        awakening.signal(s,m)
    elif pattern=='howl':
        for ally in s['pack']:
            if ally is not m and ally['hp'] and ally.get('species',-5)//5==m.get('species',-5)//5:ally['called']=3
    if pattern=='rip':armor//=2
    extra={'ram':6,'despair':5,'rip':2}.get(pattern,0)
    return max(2,base+extra+threat(s)+5*bool(m.get("rage"))-armor)

def combo(s,m,now,damage):
    chain=s.get('flurry',{})
    count=1
    if chain.get('foe')==m['id'] and 0<=now-chain['at']<=2.4:
        count=chain['count']%5+1
    s['flurry']=dict(foe=m['id'],at=now,count=count)
    if count==5:
        s['energy']=min(100,s['energy']+8)
        return damage*2
    if count!=3:return damage
    s['energy']=min(100,s['energy']+4)
    return damage+max(5,damage//2)

def sweep(s,m,damage):
    # Secondary hits cannot force a killing blow or decide mercy.
    hits=[]
    for other in s['pack']:
        if other is m or other['hp']<=1:continue
        if abs(other['x']-s['x'])+abs(other['y']-s['y'])>2:continue
        amount=min(other['hp']-1,damage//2)
        other['hp']-=amount
        hits.append([other['id'],amount])
    return hits

def leader(s):
    if s.get('pursuit',0)<3 or s.get('alpha_seen'):return
    live=[m for m in s['pack'] if m['hp'] and 'species' not in m and not m.get('opener')]
    if not live:return
    alpha=max(live,key=lambda m:m['hp'])
    alpha.update(elite=True,called=8,name='Вожак · '+alpha['name'],hp=alpha['hp']+18,max=alpha['max']+18)
    s['alpha_seen']=True
    s['events'].append('На запах крови вышел вожак. Беги к огню или прими бой.')
