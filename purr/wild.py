"""Per-character encounters. Only active play advances the clock, never offline time."""
import secrets,time,ranges,lineage,awakening,wayfarers
import resonance,siege,frontier,letters,realm,night,terrain,hunt,instinct,patrol140
from functools import lru_cache

SPAWNS=((-5,-2),(4,-1),(4,6),(-4,6),(1,-6),(6,2),(-2,6),(-3,-6))
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
ACTIONS={'prowl','wild_instinct','wild_windup','wild_charge','wild_finish','wild_auto','wild_strike','wild_assist','wild_sweep','wild_dodge','wild_block','wild_spare','sunrise','contract'}
TASKS={'roads':(12,14),'resolve':(2,20),'guard':(1,12)}
def distance(s,m):return abs(m['x']-s['x'])+abs(m['y']-s['y'])
def safe(z,x,y):
    if abs(x)+abs(y)<=1 or (abs(x)==8 and not y):return True
    return any(n['zone']==z and abs(n['x']-x)+abs(n['y']-y)<=1 for n in realm.PEOPLE)
SCOUTS=((24,0),(-26,0),(0,26),(0,-26),(-43,0),(0,-43))
def spawn(idx,i):
    if i>=32:
        m=spawn(idx,(i-32)%3)
        x,y=SCOUTS[i-32]
        m.update(x=x,y=y,den=[x,y],hp=m['hp']+15,max=m['max']+15,name='Скиталец · '+m['name'])
        return m
    if i>=12:return ranges.spawn(idx,i-12)
    t=i%3
    slot=((13 if idx in (4,10,11) else 10 if idx in (5,6,9) else 8),
          (14 if idx in (5,9,11) else 9),11)[t]
    hp=26+idx*5+6*t
    if i>=5:
        nightfall=(time.time()/60)%24
        dark=nightfall<6 or nightfall>=18
        _,slot=hunt.KINDS[(idx+i+3*int(dark))%len(hunt.KINDS)]
        if dark:hp+=4
    x,y=SPOTS[i]
    if i>=len(SPAWNS):hp+=10
    m=dict(id=secrets.token_hex(6),slot=slot,x=x,y=y,hp=hp,max=hp,
           mode='roam',strike=0,turn=0,beat=0)
    awakening.identify(m,idx,i)
    if i>=5 and dark:
        m['name']='Ночь · '+m['name']
        if i in (6,10):
            m.update(nocturnal=True,name='Сумрак · '+awakening.SPECIES[m['breed']][0])
    return m
def init(s):
    d=s['daily']
    d.setdefault('sunrise',False);d.setdefault('taken',[])
    for key in TASKS:d.setdefault(key,0)
    s.setdefault('mercy_marks',0)
    s.setdefault('renown',{})
    z=s['region']
    if s.get('wild_zone')!=z:
        s.update(alpha_seen=False,wild_zone=z,pack=[spawn(realm.ZONES.index(z),i) for i in range(len(SPAWNS))],
                 wild_at=time.time()+2,wild_hit=None)
    if len(s['pack'])==5 and not s.get('hunts',{}).get('run'):
        s['pack'].extend(spawn(realm.ZONES.index(z),i) for i in range(5,len(SPAWNS)))
    if s.get('first_night')=='danger' and not night.active(s):s['first_night']='flee'
    for i,m in enumerate(s['pack']):
        if m.get('opener') and m['hp'] and not night.active(s):m=s['pack'][i]=spawn(0,i)
        awakening.identify(m,realm.ZONES.index(z),i)
        if m.get('breed')==4:m.setdefault('territory',[m['x'],m['y']])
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
    if s.get('first_night')=='danger' and (k in ('move','drift','ember_start','moon_start','rest') or not s['hp']):
        night.resolve(s,'fall' if not s['hp'] else 'flee' if k in ('move','drift') else 'ward')
        for i,m in enumerate(s['pack']):
            if m.get('opener'):s['pack'][i]=spawn(0,i)
    if k in ('rest','return_home') or old['region']!=s['region']:s['pursuit']=0
    if k in ('move','drift','rest','return_home','hunt_start') or old['region']!=s['region']:
        s.pop('windup',None)
        if k not in ('move','drift') or old['region']!=s['region'] or safe(s['region'],s['x'],s['y']):
            for effect in ('web_until','venom','slow_until','counter'):s.pop(effect,None)
    if k in ('move','drift'):
        dx,dy=s['x']-old['x'],s['y']-old['y']
        if abs(dx)+abs(dy)==1:s['heading']=[dx,dy]
        if max(abs(s['x']),abs(s['y']))>8 and not s['hunts']['run'] and len(s['pack'])==len(SPAWNS):
            occupied={(m['x'],m['y']) for m in s['pack'] if m['hp']}|{(s['x'],s['y'])}
            for i,point in enumerate(frontier.RANGERS,len(SPAWNS)):
                m=spawn(realm.ZONES.index(s['region']),i)
                if point in occupied:m.update(hp=0,mode='gone',respawn=time.time()+5)
                s['pack'].append(m)
        ranges.expand(s)
        if not s['hunts']['run'] and len(s['pack'])==32 and max(abs(s['x']),abs(s['y']))>=22:
            for i,point in enumerate(SCOUTS,32):
                m=spawn(realm.ZONES.index(s['region']),i)
                if point==(s['x'],s['y']) or any((a['x'],a['y'])==point for a in s['pack']):
                    m.update(hp=0,mode='gone',respawn=time.time()+5)
                s['pack'].append(m)
        advance(s,time.time())
def settle(s,m,way,now):
    m.update(hp=0,mode='gone',strike=0,respawn=now+55)
    bonus=m.pop('talent_dust',0)
    if way=='kill':s['bell']['dust']+=bonus
    if m.get('elite'):hunt.add(s['hunts'],'elite')
    if m.get('shade'):
        hunt.add(s['hunts'],'shades')
        return
    if 'species' in m:ranges.record(s,m)
    if m.get('opener'):night.resolve(s,way)
    s['pursuit']=min(9,s.get('pursuit',0)+1) if way=='kill' else max(0,s.get('pursuit',0)-2)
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
    if m.get('elite'):
        s['pursuit']=0
        xp+=15
        s['bell']['dust']+=10
        text+=' · вожак · +10 пыли'
        if m.get('guardian') is not None:
            s['village']['supplies']+=3
            text+=' · логово · +3 припаса'
    night.leader(s)
    s['xp']+=xp;s['coins']+=coins
    realm.note(s,way,m['name'],text+f' · +{xp} опыта · +{coins} монет',{'foe':m['id']},xp=xp,coins=coins)
    patrol140.on_hunt(s,m,way)
def pulse(s,m,kind,damage):
    s['wild_hit']=dict(id=secrets.token_hex(5),foe=m['id'],kind=kind,damage=damage)
SPOTS=SPAWNS+frontier.RANGERS+ranges.SPOTS+SCOUTS
@lru_cache(maxsize=48)
def pursuit(z,goal):
    queue=[goal]
    distances={goal:0}
    for point in queue:
        if distances[point]>=36:continue
        for i,j in DIRECTIONS:
            x,y=point[0]+i,point[1]+j
            if (x,y) in distances or max(abs(x),abs(y))>frontier.EDGE or terrain.blocked(z,x,y) or safe(z,x,y):continue
            distances[x,y]=distances[point]+1
            queue.append((x,y))
    return distances

def advance(s,now):
    if now<s['wild_at'] or not s['hp'] or s['echo'] or s.get('moon') or s['embers']['lane'] is not None:return
    s['wild_at']=now+(.82 if s['hunts']['run'] else 1.45-night.threat(s)*.1)
    z=s['region'];idx=realm.ZONES.index(z)
    shield=safe(z,s['x'],s['y'])
    awakening.venom(s,now,shield)
    radius=3+night.threat(s)//2+(idx>=3)+(s['renown'].get(z,0)<0)-(identity(s)=='warden')
    occupied={(m['x'],m['y']) for m in s['pack'] if m['hp']}
    distances=None
    attacker=None
    for i,m in enumerate(s['pack']):
        if not m['hp']:
            if m.get('shade'):continue
            if now>=m['respawn'] and SPOTS[i] not in occupied and sum(abs(a-b) for a,b in zip(SPOTS[i],(s['x'],s['y'])))>2:
                s['pack'][i]=spawn(idx,i);occupied.add(SPOTS[i])
            continue
        m['beat']+=1
        d=distance(s,m)
        if (m.get('nocturnal') and not wayfarers.night(now) and d>4 and m['hp']==m['max']
            and not m.get('elite') and not s['watch']['raid'] and m['mode']=='roam'):
            m.pop('nocturnal')
            m.update(name=awakening.SPECIES[m['breed']][0],hp=m['hp']-4,max=m['max']-4)
        opening=m.get('opener') and night.active(s)
        if m.get('opener') and not opening:continue
        raid=s['watch']['raid'] if not s['hunts']['run'] else None
        raiding=raid and m['id'] in raid['ids'] and (shield or d>1)
        if raiding:rx,ry=raid.get('point',(0,0))
        if raiding and abs(m['x']-rx)+abs(m['y']-ry)<=2 and m.get('stun',0)<=now:
            siege.fight(s,m,now)
            continue
        if m.get('stun',0)>now:continue
        fleeing=(not raiding and not opening and not m.get('elite') and 'breed' in m
                 and m['hp']*4<=m['max'] and d<=3 and not m.get('retreated') and not m['strike'])
        if fleeing:
            m['retreated']=True
            if m.get('breed') in (2,3,6,9,11) and not s['hunts']['run'] and not raid:
                m['withdraw_until']=m['beat']+2
            else:awakening.signal(s,m)
        fleeing=fleeing or (not raiding and not opening and awakening.retreating(m))
        if not fleeing and (not shield or opening) and d<=1 and not attacker and m.get('stun',0)<=now:
            attacker=m
            if not m['strike'] or now-m['strike']>4:
                night.prepare(s,m,now)
            elif now>=m['strike']:
                armor=sum(it['bonus'] for it in realm.gear(s) if it['slot']=='armor')
                dmg=night.hurt(s,m,7+idx+i%3,(3 if s['armor'] else 0)+armor+s['armor_upgrade'])
                if m.get('curse'):dmg=resonance.incoming(s,m,dmg)
                run=s['hunts']['run']
                if run and run.get('endless'):
                    dmg=max(2,dmg+run['wave']//4-3*run['buffs'].get('shell',0)-s['bell']['stats']['guard']//4)
                m.update(mode='lunge',strike=0)
                dmg=ranges.incoming(s,m,dmg)
                dmg=instinct.defend(s,m,awakening.impact(s,m,dmg,now),now)
                if letters.rescue(s,dmg,now):
                    m.update(mode='roam',stun=now+3)
                    pulse(s,m,'rescue',0)
                else:
                    s['hp']=max(0,s['hp']-dmg)
                    pulse(s,m,'hit',dmg)
                if not s['hp']:realm.note(s,'ambush',m['name'],'Засада · вернись к костру')
            continue
        m['strike']=0
        order,goal=awakening.plan(s,m,d,shield,raiding) if not fleeing else ('flee',None)
        def allowed(x,y):
            return (max(abs(x),abs(y))<=frontier.EDGE and not terrain.blocked(z,x,y)
                    and (x,y) not in occupied and (x,y)!=(s['x'],s['y'])
                    and not safe(z,x,y) and ranges.inside(m,x,y))
        origin=m['x'],m['y']
        if awakening.special_move(s,m,order,goal,allowed,now):
            occupied.discard(origin);occupied.add((m['x'],m['y']))
            continue
        ranges.sense(s,m,d,shield,raiding)
        called=m.get('called',0)
        if called:m['called']-=1
        chase=bool(m.get("shade")) or not shield and d<=radius+(4 if called else 0) and (called or not attacker)
        if m.get('nocturnal') and not shield and d<=radius+2:chase=True
        if 'species' in m:chase=not shield and bool(called)
        if order in ('guard','stalk','flee'):
            chase=False
            if goal==origin:
                m['mode']='guard'
                continue
        m['mode']=order if order in ('guard','stalk','flee') else 'chase' if chase else 'roam'
        if not order and not chase and not raiding and secrets.randbelow(5)==0:continue
        if chase and distances is None:distances=pursuit(z,(s['x'],s['y']))
        if raiding:
            chase=True;m['mode']='chase'
        moves=[]
        for dx,dy in DIRECTIONS:
            x,y=m['x']+dx,m['y']+dy
            if not allowed(x,y):continue
            if order=='flee':
                moves.append((-abs(x-s['x'])-abs(y-s['y']),x,y));continue
            if order in ('guard','stalk'):
                moves.append((abs(x-goal[0])+abs(y-goal[1]),x,y));continue
            if chase and not raiding and m.get('breed') in (0,7) and called and d>2:
                # Favor opposite flanks while retaining the obstacle-aware distance.
                a,b=DIRECTIONS[i%4]
                moves.append((3*distances.get((x,y),999)+abs(x-s['x']-a)+abs(y-s['y']-b),x,y))
                continue
            moves.append((min(pursuit(z,(rx+a,ry+b)).get((x,y),999) for a,b in DIRECTIONS) if raiding else distances.get((x,y),999) if chase else 0,x,y))
        if not moves:continue
        _,x,y=min(moves) if chase or order in ('flee','guard','stalk') else secrets.choice(moves)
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
        or (safe(s['region'],s['x'],s['y']) and not (night.active(s) and m.get('opener'))) or s['echo'] or s['embers']['lane'] is not None):raise ValueError()
    if k=='wild_instinct':
        instinct.start(s,m,now)
        return
    manual=k not in ('wild_assist','wild_auto')
    if k=='wild_windup':
        realm.tick(s,'windup',.3)
        s['windup']=dict(foe=m['id'],turn=m['turn'],at=now)
        return
    windup=s.pop('windup',{})
    if k=='wild_charge':
        if (windup.get('foe')!=m['id'] or windup.get('turn')!=m['turn']
            or not .5<=now-windup['at']<=5):raise ValueError()
        realm.spend(s,'energy',14)
    if k=='wild_auto':
        if not awakening.auto_allowed(s,m):raise ValueError()
        k='wild_block' if m['mode']=='warn' and s['energy']>=5 and 0<=m['strike']-now<=.65 else 'wild_strike'
    if k=='wild_finish' and (m.get('shade') or m.get('opener') or m['hp']*4>m['max']):raise ValueError()
    if m.get('shade') and k=='wild_spare':raise ValueError()
    if k=='wild_assist' and not m.get('shade') and (m.get('elite') or m.get('opener') or m['hp']*2<=m['max']):raise ValueError()
    realm.tick(s,'wild',.38)
    m['turn']+=1
    if k=='wild_spare':
        if m['hp']*2>m['max']:raise ValueError()
        settle(s,m,'spare',now);pulse(s,m,'spare',0);return
    if k=='wild_finish':
        damage=m['hp']
        pulse(s,m,'finish',damage)
    elif k=='wild_sweep':
        realm.tick(s,'sweep',6)
        realm.spend(s,'energy',18)
        damage=16+min(18,s['power']//3)+bonuses.get('weapon',0)
        pulse(s,m,'sweep',damage)
        s['wild_hit']['splash']=night.sweep(s,m,damage)
    elif k not in ('wild_strike','wild_assist','wild_charge'):
        if m['mode']!='warn' or now>m['strike']+.6:raise ValueError()
        dodge=k=='wild_dodge'
        tell=m.get('tell') or {}
        correct=tell.get('counter')==('dodge' if dodge else 'block')
        fake=tell.get('fake',0)
        perfect=-.12<=m['strike']-now<=.42
        realm.spend(s,'energy',(15 if s.get('web_until',0)>now else 9) if dodge else 5)
        if fake and now<fake:
            pulse(s,m,'baited',0)
            return
        d['guard']+=1
        damage=0 if dodge else 6+('renew' in s['skills'])*4
        m.update(mode='stun',stun=now+(3 if dodge else 1.6),strike=0)
        if dodge:s['riposte_until']=now+3
        elif m.get('pattern')=='ram' and not tell:damage+=6
        if correct:
            if dodge:
                m['stun']+=.6
                s['counter']=dict(foe=m['id'],until=now+3)
            else:
                damage+=5
                s['energy']=min(100,s['energy']+3)
        realm.learn(s,'guard')
        pulse(s,m,'dodge' if dodge else 'block',damage)
        if correct:s['wild_hit']['read']=tell['counter']
        if perfect:
            s['wild_hit']['perfect']=True
            s['counter']=dict(foe=m['id'],until=now+3)
            if dodge and not s['hunts']['run'] and not s['watch']['raid']:
                s['slow_until']=now+1.6
                s['wild_at']=max(s['wild_at'],now+2.4)
                m['stun']+=1.2
            elif not dodge:awakening.break_guard(s,m,now,safe,False)
        frontier.echo(s,m,k,now)
    else:
        damage=12+min(8,s['power']//4)+(5 if s['weapon'] else 0)+bonuses.get('weapon',0)+bonuses.get('accessory',0)
        damage+=3*(identity(s)=='fang')+2*('claw' in s['skills'])
        if m.get('stun',0)>now:damage+=6
        counter=s.pop('counter',{})
        countered=counter.get('foe')==m['id'] and counter['until']>=now
        chain=s.get('flurry',{})
        linked=chain.get('foe')==m['id'] and 0<=now-chain['at']<=2.4
        if (m['turn']%4==0 and m.get('stun',0)<=now and m.get('broken',0)<=now
            and not linked and k!='wild_charge' and not countered):
            damage=0 if m['slot'] in (8,10,14) else damage//3
            pulse(s,m,'evade' if not damage else 'parry',damage)
        else:
            if s.pop('riposte_until',0)>now:damage+=7
            if countered:damage+=10
            if k=='wild_charge':damage=damage*2+4
            damage=night.combo(s,m,now,damage)
            pulse(s,m,'slash',damage)
            hit=s['wild_hit']
            hit.update(combo=s['flurry']['count'],counter=countered,charged=k=='wild_charge')
            if k=='wild_charge' or hit['combo']==5:
                awakening.break_guard(s,m,now,safe)
    if (manual and k in ('wild_strike','wild_charge') and damage>0 and m['mode']=='warn'
            and (m.get('tell') or {}).get('counter')=='interrupt' and m['strike']-now>.4):
        awakening.break_guard(s,m,now,safe,False)
        s['wild_hit']['read']='interrupt'
    damage=lineage.combat(s,m,k,damage,now)
    damage=ranges.chain(s,m,damage,now)
    if k=='wild_assist' and not m.get('shade'):
        damage=min(damage,m['hp']-m['max']//2)
    damage=instinct.attack(s,m,k,damage,now,manual)
    s['wild_hit']['damage']=damage
    damage=hunt.strike(s,m,damage)
    damage=resonance.strike(s,m,damage,now)
    if m.get('shade') and m['elite'] and not m.get('rage') and 2*(m['hp']-damage)<=m['max']:
        m.update(rage=True,pattern='ram',mode='warn',strike=now+1.4,stun=0)
        damage=min(damage,m['hp']-1)
        s['wild_hit']['damage']=damage
    if k=='wild_finish':
        damage=m['hp']
        s['wild_hit']['damage']=damage
    m['hp']=max(0,m['hp']-damage)
    if not m['hp']:settle(s,m,'kill',now)
    elif not m['strike'] and m.get('stun',0)<=now:
        if ('breed' in m and not m.get('opener') and not m.get('elite') and
            m['hp']*4<=m['max'] and not m.get('retreated')):m['mode']='flee'
        else:night.prepare(s,m,now)
