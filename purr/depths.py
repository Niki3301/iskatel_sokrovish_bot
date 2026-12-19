"""Three connected survey maps per region. Never send unopened caches to clients."""
from functools import lru_cache
import forgepath
import random
import realm
import hearth

DIRECTIONS=((1,0),(0,1),(-1,0),(0,-1))
TITLES=('Заросшая шахта','Подземная река','Зал забытых имён')
SIDES=('на восток','на юг','на запад','на север')
GUARDIANS=('Шахтный страж','Речной змей','Хранитель имён')
# name, strike, mitigation, recovery per turn, heal, counter bonus and aura.
INSTINCT={
    'claw':('Ярость хищника',5,0,0,0,0,'#ff8159'),
    'renew':('Второе дыхание',0,2,0,3,0,'#80e3aa'),
    'shadow':('Тихий шаг',1,5,0,0,0,'#bd8cff'),
    'mystic':('Лунный прилив',0,0,4,0,0,'#8dcfff'),
    'tracker':('Чутьё следопыта',1,0,0,0,4,'#ffce87'),
    'alchemy':('Живой настой',0,0,1,3,0,'#c7e37c'),
    'artisan':('Закалённая лапа',3,2,0,0,0,'#f1ab80'),
    'beast':('Зов зверя',2,0,2,0,0,'#f0bd69'),
    'lord':('Стойка стража',0,7,0,0,1,'#93b7ff'),
    'anomaly':('Эхо двойника',2,0,0,0,3,'#e28ef6'),
}

def instinct_form(s):
    return next((key for key in reversed(s['skills']) if key in INSTINCT),
                {'fang':'claw','warden':'lord','balance':'anomaly'}.get(s.get('nature'),'beast'))

def at_entrance(s,z):
    return (z in s['village']['choices'] and realm.near(s,*hearth.site(z)) and s['hp']>0
            and not s['hunts']['run'] and not s['echo'] and not s['bell']['battle']
            and s['embers']['lane'] is None and not s.get('moon'))

@lru_cache(maxsize=36)
def layout(z,level):
    rng=random.Random('bell-r1-'+z+str(level))
    stack=[(1,1)]
    road=set(stack)
    while stack:
        x,y=stack[-1]
        free=[(x+2*i,y+2*j) for i,j in DIRECTIONS if 0<x+2*i<16 and 0<y+2*j<16 and (x+2*i,y+2*j) not in road]
        if not free:
            stack.pop();continue
        u,v=rng.choice(free)
        road.update(((u,v),((x+u)//2,(y+v)//2)));stack.append((u,v))
    for _ in range(34):
        x,y=rng.randint(1,15),rng.randint(1,15)
        if (x+y)%2:road.add((x,y))
    cells=sorted(road-{(1,1),(15,15),(2,1),(1,2)})
    rng.shuffle(cells)
    objects={cells.pop():k for k in ['chest']*7+['rock']*9+['trap']*(4+level*3)+['spring']*4+['echo']*3+['event']*4}
    return road,objects

OBJECTIVES=(
    ('Подними ворот шахты',('winch',)),
    ('Пройди к речному шлюзу',('sluice',)),
    ('Верни два имени на печать',('rune','rune')),
)
OBJECT_NAMES=dict(winch='ворот',sluice='шлюз',rune='печать')
# Layout 2: authored routes in the legacy coordinate space so the guardian,
# viewport and serialization retain their original contract.
ROUTES=(
    # Mine: the blocked gallery is short; a dry crawlway circles around it.
    (((1,1),(1,5),(12,5),(12,11),(15,11),(15,15)),
     ((3,5),(3,2),(9,2),(9,5)),((6,5),(6,9),(12,9)),
     ((6,9),(3,9),(3,12)),((12,11),(9,11),(9,14))),
    # River: follow the dry banks to the sluice, or ford the fast water.
    (((1,1),(5,1),(5,12),(15,12),(15,15)),
     ((5,3),(13,3),(13,12)),((5,7),(13,7)),
     ((9,3),(9,7)),((5,10),(2,10),(2,14)),((10,12),(10,15))),
    # Hall: two separated wings feed the south gallery, with cross-passages.
    (((1,1),(8,1),(8,13),(15,13),(15,15)),
     ((8,4),(2,4),(2,10),(8,10)),((8,4),(14,4),(14,10),(8,10)),
     ((2,7),(5,7),(5,10)),((14,7),(11,7),(11,4)),
     ((8,13),(6,13),(6,15))),
)
FIXTURES=(
    {(6,5):'rock',(7,5):'rock',(12,5):'winch',(9,2):'chest',(3,12):'spring',(9,14):'event'},
    {(13,3):'sluice',(13,4):'rapid',(13,6):'rapid',**{(x,7):'rapid' for x in range(6,13)},
     (2,14):'spring',(10,15):'chest',(9,3):'event'},
    {(2,7):'rune',(14,7):'rune',(6,15):'chest',(5,7):'echo',(11,7):'echo',(8,8):'spring'},
)
ROUTE_HINTS=(
    'Короткая галерея через завалы тратит энергию. Северный обход длиннее, но свободен.',
    'По берегу можно идти без потерь. Открой шлюз, чтобы остановить течение на переправе.',
    'Имена спрятаны в разных крыльях. Верни оба: одно само по себе лестницу не откроет.',
)

@lru_cache(maxsize=36)
def authored_layout(z,level):
    road=set()
    for path in ROUTES[level]:
        for (x,y),(u,v) in zip(path,path[1:]):
            road.update((a,b) for a in range(min(x,u),max(x,u)+1) for b in range(min(y,v),max(y,v)+1))
    fixtures=FIXTURES[level]
    marks={p:k for p,k in fixtures.items() if k in OBJECT_NAMES or k=='rapid'}
    items={p:k for p,k in fixtures.items() if p not in marks}
    # Region-specific caches do not obstruct authored routes or overwrite landmarks.
    rng=random.Random('gallery-63-'+z+str(level))
    sites=sorted(road-set(fixtures)-{(1,1),(15,15),(2,1),(1,2),(15,14)})
    for p,k in zip(rng.sample(sites,5),('chest','chest','echo','trap','trap')):
        items[p]=k
    return road,items,marks

def scene_layout(d,z,level):
    if d.get('geometry')==2:return authored_layout(z,level)
    road,items=layout(z,level)
    return road,items,landmarks(z,level) if d.get('route') else {}



@lru_cache(maxsize=36)
def landmarks(z,level):
    """Reuse the original connected map. Put the objectives off the direct route when possible."""
    road,items=layout(z,level)
    def distances(start):
        steps={start:0}
        queue=[start]
        for x,y in queue:
            for dx,dy in DIRECTIONS:
                p=x+dx,y+dy
                if p in road and p not in steps:
                    queue.append(p);steps[p]=steps[x,y]+1
        return steps
    start,end=distances((1,1)),distances((15,15))
    free=road-set(items)-{(1,1),(15,15),(2,1),(1,2),(14,15),(15,14)}
    def key(p):
        return (min(12,start[p]+end[p]-start[15,15]),-abs(start[p]-end[p]),p)
    targets={}
    for kind in OBJECTIVES[level][1]:
        candidates={p for p in free if all(abs(p[0]-x)+abs(p[1]-y)>=6 for x,y in targets)}
        p=max(candidates or free,key=key)
        targets[p]=kind
        free.remove(p)
    if level==1:
        # The flooded cells cost energy, but never block the return path.
        u,w=next(iter(targets))
        for p in sorted(free,key=lambda p:(abs(p[0]-u)+abs(p[1]-w),p))[:6]:
            targets[p]='rapid'
    return targets


def route_objective(d,z,level):
    if not d.get('route'):return None
    _,_,marks=scene_layout(d,z,level)
    remaining=[(x,y,kind) for (x,y),kind in marks.items()
               if kind!='rapid' and y*17+x not in d.get('used',())]
    need=len(OBJECTIVES[level][1])
    return dict(text=OBJECTIVES[level][0],done=need-len(remaining),total=need,
                targets=[(x,y,OBJECT_NAMES[kind]) for x,y,kind in remaining])


def pattern(g,level):
    if not g.get('variant') or level==0:return 'strike' if g['turn']%2 else 'open'
    if level==1:return ('open','current','open','lunge')[g['turn']%4]
    return ('open','mirror','open','strike')[g['turn']%4]

def view(s):
    z=s['region']
    d=s['village'].get('maps',{}).get(z,{'geometry':2,'route':1})
    level=d.get('level',0)
    if level>=3:return dict(level=3)
    road,items,marks=scene_layout(d,z,level)
    x,y=d.get('pos',[1,1])
    goal=route_objective(d,z,level)
    radius=3+int('tracker' in s['skills'])
    tiles=[]
    for j in range(y-radius,y+radius+1):
        for i in range(x-radius,x+radius+1):
            p=(i,j)
            kind='wall' if p not in road else 'exit' if p==(15,15) else 'floor' if j*17+i in d.get('used',[]) else marks.get(p,items.get(p,'floor'))
            tiles.append([i,j,kind])
    fight=d.get('guardian')
    guardian=None
    if fight:
        active=fight.get('instinct',{})
        name,_,_,_,_,_,aura=INSTINCT[active.get('key') or instinct_form(s)]
        move=pattern(fight,level)
        guardian=dict(name=GUARDIANS[level],hp=fight['hp'],max=22+8*level,warning=move!='open',move=move,
                      instinct=dict(name=name,aura=aura,charge=s.get('depth_focus',0),turns=active.get('left',0)))
    return dict(event=describe(d['pending']) if 'pending' in d else None,guardian=guardian,level=level,title=TITLES[level],pos=[x,y],radius=radius,tiles=tiles,
                revision=d.get('revision',0),report=d.get('report','Найди лестницу в юго-восточном углу.'),
                count=len(d.get('used',[])),goal=goal,hint=ROUTE_HINTS[level] if d.get('geometry')==2 else None)

def move(s,a):
    v=s['village'];z=s['region'];direction=a.get('direction')
    if (z!=a.get('zone') or not at_entrance(s,z)
        or type(direction)!=int or not 0<=direction<4):raise ValueError()
    d=v.setdefault('maps',{}).setdefault(z,dict(level=0,pos=[1,1],revision=0,used=[],route=1,geometry=2))
    level=d['level']
    if 'pending' in d or 'guardian' in d or level>=3 or d['revision']!=a.get('revision'):raise ValueError()
    road,items,marks=scene_layout(d,z,level)
    x,y=d['pos'];dx,dy=DIRECTIONS[direction];u,w=x+dx,y+dy
    if (u,w) not in road:raise ValueError()
    code=w*17+u;kind=marks.get((u,w),items.get((u,w))) if code not in d['used'] else None
    if (kind=='rock' and s['energy']<3) or (kind=='winch' and s['energy']<4):raise ValueError()
    realm.tick(s,'depth',.18)
    d['revision']+=1
    d['report']='Тропа ведёт '+SIDES[direction]+'.'
    if kind:
        if kind=='winch':
            realm.spend(s,'energy',4)
            v['supplies']+=2
            d['report']='Ворот поднят · −4 энергии, +2 припаса.'
        elif kind=='sluice':
            d['report']='Шлюз открыт. Течение на этом этаже стихло.'
        elif kind=='rune':
            s['bell']['dust']+=2
            d['report']='Имя вернулось на печать · +2 пыли.'
        elif kind=='rapid':
            goal=route_objective(d,z,level)
            if goal['done']<goal['total']:
                s['energy']=max(0,s['energy']-3)
                d['report']='Течение мешает идти · потеряно до 3 энергии.'
        elif kind=='event':
            d['pending']=random.SystemRandom().randrange(50)
            d['report']='Ты нашёл скрытый проход.'
        elif kind=='rock':
            realm.spend(s,'energy',3);v['supplies']+=1
            d['report']='Завал разобран · −3 энергии, +1 припас.'
        elif kind=='chest':
            s['stock'][z]=s['stock'].get(z,0)+2;s['coins']+=4+level
            d['report']=f'Тайник · +2 материала и {4+level} монет.'
        elif kind=='spring':
            s['hp']=min(100,s['hp']+12);s['energy']=min(100,s['energy']+10)
            d['report']='Тёплый источник · +12 здоровья и +10 энергии.'
        elif kind=='trap':
            loss=6+level*3
            if 'shadow' in s['skills']:loss//=2
            s['hp']=max(1,s['hp']-loss)
            d['report']=f'Обвал · потеряно до {loss} здоровья.'
        else:
            v['bond']+=1;s['bell']['dust']+=4
            d['report']='В стене мерцает эхо. Дружба +1, пыль +4.'
        if kind!='rapid':d['used'].append(code)
    d['pos']=[u,w]
    if (u,w)==(15,15):
        goal=route_objective(d,z,level)
        if goal and goal['done']<goal['total']:
            d['report']='Лестница закрыта. Сначала выполни цель этажа.'
            return
        d['guardian']=dict(hp=22+8*level,turn=0,variant=2,retreat=[x,y])
        d['report']=GUARDIANS[level]+' преградил путь к лестнице.'

def fight_guardian(s,a,weapon=0):
    v=s['village'];z=s['region'];d=v.get('maps',{}).get(z,{})
    g=d.get('guardian');op=a.get('op');level=d.get('level',3)
    if (not g or not 0<=level<3 or d.get('pos')!=[15,15] or not at_entrance(s,z)
        or a.get('zone')!=z or type(a.get('revision'))!=int or a['revision']!=d['revision']
        or op not in ('strike','guard','retreat','instinct','dodge')):raise ValueError()
    move=pattern(g,level)
    if op=='dodge' and move!='current':raise ValueError()
    if op=='strike' and s['energy']<4:raise ValueError()
    if op=='instinct' and (s.get('depth_focus',0)!=100 or 'instinct' in g):raise ValueError()
    # Turn-based replies are serialized and tied to the current revision.
    # The movement rate limit must not swallow the first tap on arrival.
    d['revision']+=1
    if op=='instinct':
        key=instinct_form(s)
        s['depth_focus']=0
        g['instinct']=dict(key=key,left=3)
        d['report']=INSTINCT[key][0]+' · действует три хода.'
        return
    if op=='retreat':
        d.update(pos=g['retreat'],report='Ты отошёл от лестницы. Страж снова на посту.')
        del d['guardian'];return
    warning=move!='open'
    power=mitigation=energy=heal=counter=0
    active=g.get('instinct')
    if active:
        _,power,mitigation,energy,heal,counter,_=INSTINCT[active['key']]
        active['left']-=1
        if not active['left']:del g['instinct']
    riposte=5+counter
    if op=='strike':
        s['energy']-=4
        damage=min(14,7+s.get('power',0)//10+max(0,weapon)//4)+power
        if move=='mirror':damage//=2
        g['hp']=max(0,g['hp']-damage)
    elif op=='dodge':
        riposte=8+counter
        s['energy']=min(100,s['energy']+4)
        g['hp']=max(0,g['hp']-riposte)
    else:
        if move=='current':riposte=max(3,riposte-2)
        elif move=='mirror':riposte+=3
        s['energy']=min(100,s['energy']+(2 if move=='current' else 6))
        if warning:g['hp']=max(0,g['hp']-riposte)
    s['energy']=min(100,s['energy']+energy)
    s['hp']=min(100,s['hp']+heal)
    if not active and (op=='strike' or warning):s['depth_focus']=min(100,s.get('depth_focus',0)+25)
    if not g['hp']:
        del d['guardian']
        d.update(level=level+1,pos=[1,1],used=[],route=1,report='Страж побеждён. Следующая лестница на юго-востоке.')
        s['xp']+=30;s['essence']+=2;v['supplies']+=6
        trophy=forgepath.claim(s,'depth')
        d['report']+=trophy
        realm.learn(s,'scout')
        realm.note(s,'depth',z,GUARDIANS[level]+' побеждён · +30 опыта, +2 эссенции, +6 припасов'+trophy,dict(level=level),xp=30)
        return
    if warning and op=='strike':
        s['hp']=max(1,s['hp']-(9+4*level+(3 if move=='current' else 0)-mitigation))
        if s['hp']==1:
            del d['guardian']
            d.update(pos=[1,1],report='Страж вытеснил тебя ко входу. Подлечись перед новой попыткой.')
            return
        d['report']='Страж ударил в ответ. Следи за замахом.'
    elif op=='dodge':d['report']=f'Ты ушёл от течения и ответил: {riposte} урона.'
    else:d['report']=f'Удар отражён. Контратака нанесла {riposte} урона.' if warning else 'Страж готовит новый приём.'
    g['turn']+=1

# A landmark determines the reward. A separate obstacle determines cost and choices.
LANDMARKS=(
 ('Разбитая обсерватория','dust',8),('Затонувшая аптека','potion',2),
 ('Кладовая некроманта','essence',1),('Гнездо янтарных пчёл','bond',4),
 ('Корабль под горой','supplies',4),('Лавка без дверей','coins',15),
 ('Часы, идущие вспять','xp',20),('Медная жила','material',3),
 ('Мельница снов','dust',10),('Последняя теплица','supplies',5))
OBSTACLES=(
 ('Старый механизм заржавел. Провернуть его вручную?','energy',6),
 ('Смотритель не пропустит без платы.','coins',5),
 ('Ход затоплен. Для плота придётся разобрать часть припасов.','supplies',2),
 ('Тропа проходит через колючие заросли.','hp',7),
 ('У двери скулит истощённый волчонок. Покормишь его?','fish',1))
LABELS=dict(coins='монеты',dust='пыль',bond='дружба',potion='зелья',material='материалы',
            supplies='припасы',xp='опыт',energy='энергия',hp='здоровье',essence='эссенция',fish='рыба')

def describe(code):
    place,key,n=LANDMARKS[code//5]
    message,cost,m=OBSTACLES[code%5]
    return dict(place=place,text=message,price=LABELS[cost]+' −'+str(m),gift=LABELS[key]+' +'+str(n))

def decide(s,a):
    z=s['region'];v=s['village'];d=v.get('maps',{}).get(z)
    if (not d or 'pending' not in d or z!=a.get('zone') or a.get('revision')!=d['revision']
        or not at_entrance(s,z) or type(a.get('accept'))!=bool):raise ValueError()
    code=d['pending'];place,key,n=LANDMARKS[code//5];_,cost,m=OBSTACLES[code%5]
    if a['accept']:
        if cost=='hp' and s['hp']<=m:raise ValueError()
        realm.spend(dict(supplies=v,fish=s['stock']).get(cost,s),cost,m)
        if key=='potion':s['inventory'].extend(['Зелье восстановления']*n)
        elif key=='material':s['stock'][z]=s['stock'].get(z,0)+n
        else:
            wallet=dict(bond=v,supplies=v,dust=s['bell']).get(key,s)
            wallet[key]+=n
        d['report']=place+' · '+describe(code)['gift']
        realm.learn(s,'help' if cost=='fish' else 'scout')
    else:d['report']=place+' осталось позади.'
    del d['pending']
    d['revision']+=1
    realm.note(s,'depth_event',place,d['report'],dict(event=code),accepted=a['accept'])
