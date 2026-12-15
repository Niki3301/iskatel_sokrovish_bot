"""Per-character encounters. Only active play advances the clock, never offline time."""
import secrets,time
import realm

PACKS=(
 ('Рыжий клык','Секач','Травяной волк'),
 ('Шорох','Мшистый вепрь','Гончая чащи'),
 ('Охотник долины','Камнелоб','Пепельный клык'),
 ('Бродяга крыш','Рыночный громила','Ночная гончая'),
 ('Жарогрив','Углеед','Пёс пепла'),
 ('Инеевый волк','Барс метели','Белый клык'),
 ('Туманный ловец','Соляной вепрь','Гроза отмели'),
 ('Подземный рык','Рудокоп','Пёс шахты'),
 ('Изгой','Дикий бивень','Сборщик дани'),
 ('Пожиратель снов','Лунный барс','Бесплотный'),
 ('Златогрив','Страж тропы','Гончая храма'),
 ('Небесный хищник','Звёздный барс','Вестник бури'))
SPAWNS=((-5,-2),(4,-1),(4,6),(-4,6),(1,-6))
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
ACTIONS={'prowl','wild_strike','wild_dodge','wild_block','wild_spare','sunrise','contract'}
TASKS={'roads':(12,14),'resolve':(2,20),'guard':(1,12)}
def distance(s,m):return abs(m['x']-s['x'])+abs(m['y']-s['y'])
def safe(z,x,y):
    if abs(x)+abs(y)<=1 or (abs(x)==8 and not y):return True
    return any(n['zone']==z and abs(n['x']-x)+abs(n['y']-y)<=1 for n in realm.PEOPLE)
def spawn(idx,i):
    t=i%3
    slot=((13 if idx in (4,10,11) else 10 if idx in (5,6,9) else 8),
          (14 if idx in (5,9,11) else 9),11)[t]
    hp=26+idx*5+6*t
    x,y=SPAWNS[i]
    return dict(id=secrets.token_hex(6),name=PACKS[idx][t],slot=slot,x=x,y=y,hp=hp,max=hp,
                mode='roam',strike=0,turn=0,beat=0)
def init(s):
    d=s['daily']
    d.setdefault('sunrise',False);d.setdefault('taken',[])
    for key in TASKS:d.setdefault(key,0)
    s.setdefault('mercy_marks',0)
    s.setdefault('renown',{})
    z=s['region']
    if s.get('wild_zone')!=z:
        s.update(wild_zone=z,pack=[spawn(realm.ZONES.index(z),i) for i in range(5)],
                 wild_at=time.time()+2,wild_hit=None)
    s['nature']=identity(s)
    return s

def identity(s):
    styles=s['styles']
    good=sum(styles.get(k,0) for k in ('help','spare','donate','make','sway','rescue'))
    dark=sum(styles.get(k,0) for k in ('steal','hunt_wild','attack'))
    if good>=1.5 and dark>=1.5:return 'balance'
    if good>=1.5:return 'warden'
    if dark>=1.5:return 'fang'
    return 'kit'

def reputation(s,delta):
    z=s['region']
    s['renown'][z]=max(-12,min(12,s['renown'].get(z,0)+delta))
    s['reputation']+=delta

def track(s,k,old):
    if k=='choice':reputation(s,{'help':2,'steal':-3,'leave':0}[s['quest']])
    if k in ('errand','satchel','echo_pact','rescue'):
        delta=-2 if k=='errand' and s['chronicle'][-1]['conditions'].get('method')=='steal' else 1
        reputation(s,delta)
    if k=='move':s['daily']['roads']+=1
    if k=='attack' and (old['guard'] or old.get('dodge')):s['daily']['guard']+=1
    if k in ('rescue','guide','valley_pass','echo_pact'):s['daily']['resolve']+=1
    if s.get('wild_zone')!=s['region']:init(s)
    s['nature']=identity(s)
    if k=='move':advance(s,time.time())
def settle(s,m,way,now):
    m.update(hp=0,mode='gone',strike=0,respawn=now+55)
    s['daily']['resolve']+=1
    if way=='spare':
        if identity(s)=='balance':s['hp']=min(100,s['hp']+10)
        s['mercy']+=1;s['mercy_marks']+=1
        reputation(s,1);realm.learn(s,'spare')
        xp,coins=16,3
        text='Зверь отпущен · доверие +1'
    else:
        s['daily']['kills']+=1;s['power']+=1;realm.learn(s,'hunt_wild')
        xp,coins=11,7+min(3,max(0,s['renown'].get(s['region'],0)))
        text='Охота завершена'
    s['xp']+=xp;s['coins']+=coins
    realm.note(s,way,m['name'],text+f' · +{xp} опыта · +{coins} монет',{'foe':m['id']},xp=xp,coins=coins)
def pulse(s,m,kind,damage):
    s['wild_hit']=dict(id=secrets.token_hex(5),foe=m['id'],kind=kind,damage=damage)
def advance(s,now):
    if now<s['wild_at'] or not s['hp'] or s['echo'] or s.get('moon') or s['embers']['lane'] is not None:return
    s['wild_at']=now+1.45
    z=s['region'];idx=realm.ZONES.index(z)
    shield=safe(z,s['x'],s['y'])
    radius=3+(idx>=3)+(s['renown'].get(z,0)<0)-(identity(s)=='warden')
    occupied={(m['x'],m['y']) for m in s['pack'] if m['hp']}
    attacker=None
    for i,m in enumerate(s['pack']):
        if not m['hp']:
            if now>=m['respawn'] and SPAWNS[i] not in occupied and sum(abs(a-b) for a,b in zip(SPAWNS[i],(s['x'],s['y'])))>2:
                s['pack'][i]=spawn(idx,i);occupied.add(SPAWNS[i])
            continue
        m['beat']+=1
        d=distance(s,m)
        if not shield and d<=1 and not attacker and m.get('stun',0)<=now:
            attacker=m
            if not m['strike'] or now-m['strike']>4:
                m.update(mode='warn',strike=now+1.65)
            elif now>=m['strike']:
                armor=sum(it['bonus'] for it in realm.gear(s) if it['slot']=='armor')
                dmg=max(2,7+idx+i%3-(3 if s['armor'] else 0)-armor-s['armor_upgrade'])
                s['hp']=max(0,s['hp']-dmg);m.update(mode='lunge',strike=0)
                pulse(s,m,'hit',dmg)
                if not s['hp']:realm.note(s,'ambush',m['name'],'Засада · вернись к костру')
            continue
        m['strike']=0
        if m.get('stun',0)>now:continue
        chase=not shield and d<=radius and not attacker
        m['mode']='chase' if chase else 'roam'
        if not chase and secrets.randbelow(5)==0:continue
        moves=[]
        for dx,dy in DIRECTIONS:
            x,y=m['x']+dx,m['y']+dy
            if max(abs(x),abs(y))>8 or (x,y) in occupied or (x,y)==(s['x'],s['y']) or safe(z,x,y):continue
            moves.append((abs(s['x']-x)+abs(s['y']-y),x,y))
        if not moves:continue
        _,x,y=min(moves) if chase else secrets.choice(moves)
        occupied.discard((m['x'],m['y']));occupied.add((x,y))
        m.update(x=x,y=y)

def run(s,a,bonuses):
    k=a['kind'];now=time.time();d=s['daily']
    if k in ('sunrise','contract'):
        if a.get('day')!=d['day']:raise ValueError()
        if k=='sunrise':
            if d['sunrise']:raise ValueError()
            d['sunrise']=True
            coins,xp=secrets.choice(((15,10),(20,8),(25,5),(35,3)))
        else:
            t=a.get('task')
            if t not in TASKS or t in d['taken'] or d[t]<TASKS[t][0]:raise ValueError()
            d['taken'].append(t);coins,xp=TASKS[t][1],5
        s['coins']+=coins;s['xp']+=xp
        realm.note(s,k,'Костёр',('Сундук рассвета' if k=='sunrise' else 'Задание дня')+f' · +{coins} монет · +{xp} опыта',{'day':d['day']},coins=coins,xp=xp)
        return
    if k=='prowl':advance(s,now);return
    m=next((p for p in s['pack'] if p['id']==a.get('foe')),None)
    if (not m or not s['hp'] or not m['hp'] or distance(s,m)>1 or m['turn']!=a.get('turn')
        or safe(s['region'],s['x'],s['y']) or s['echo'] or s['embers']['lane'] is not None):raise ValueError()
    realm.tick(s,'wild',.38)
    m['turn']+=1
    if k=='wild_spare':
        if m['hp']*2>m['max']:raise ValueError()
        settle(s,m,'spare',now);pulse(s,m,'spare',0);return
    if k!='wild_strike':
        if m['mode']!='warn' or now>m['strike']+.6:raise ValueError()
        dodge=k=='wild_dodge'
        realm.spend(s,'energy',9 if dodge else 5)
        d['guard']+=1
        damage=0 if dodge else 6+('renew' in s['skills'])*4
        m.update(mode='stun',stun=now+(3 if dodge else 1.6),strike=0)
        realm.learn(s,'guard')
        pulse(s,m,'dodge' if dodge else 'block',damage)
    else:
        damage=12+min(8,s['power']//4)+(5 if s['weapon'] else 0)+bonuses.get('weapon',0)+bonuses.get('accessory',0)
        damage+=3*(identity(s)=='fang')+2*('claw' in s['skills'])
        if m.get('stun',0)>now:damage+=6
        if m['turn']%4==0 and m.get('stun',0)<=now:
            damage=0 if m['slot'] in (8,10,14) else damage//3
            pulse(s,m,'evade' if not damage else 'parry',damage)
        else:pulse(s,m,'slash',damage)
    m['hp']=max(0,m['hp']-damage)
    if not m['hp']:settle(s,m,'kill',now)
    elif not m['strike'] and m.get('stun',0)<=now:m.update(mode='warn',strike=now+1.65)
