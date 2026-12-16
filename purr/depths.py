"""Three connected survey maps per region. Never send unopened caches to clients."""
from functools import lru_cache
import random
import realm
import hearth

DIRECTIONS=((1,0),(0,1),(-1,0),(0,-1))
TITLES=('Заросшая шахта','Подземная река','Зал забытых имён')
SIDES=('на восток','на юг','на запад','на север')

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

def view(s):
    z=s['region']
    d=s['village'].get('maps',{}).get(z,{})
    level=d.get('level',0)
    if level>=3:return dict(level=3)
    road,items=layout(z,level)
    x,y=d.get('pos',[1,1])
    radius=3+int('tracker' in s['skills'])
    tiles=[]
    for j in range(y-radius,y+radius+1):
        for i in range(x-radius,x+radius+1):
            p=(i,j)
            kind='wall' if p not in road else 'exit' if p==(15,15) else 'floor' if j*17+i in d.get('used',[]) else items.get(p,'floor')
            tiles.append([i,j,kind])
    return dict(event=describe(d['pending']) if 'pending' in d else None,level=level,title=TITLES[level],pos=[x,y],radius=radius,tiles=tiles,
                revision=d.get('revision',0),report=d.get('report','Найди лестницу в юго-восточном углу.'),
                count=len(d.get('used',[])))

def move(s,a):
    v=s['village'];z=s['region'];direction=a.get('direction')
    if (z!=a.get('zone') or z not in v['choices'] or not realm.near(s,*hearth.site(z)) or not s['hp']
        or s['hunts']['run'] or s['echo'] or s['bell']['battle'] or s['embers']['lane'] is not None
        or type(direction)!=int or not 0<=direction<4):raise ValueError()
    d=v.setdefault('maps',{}).setdefault(z,dict(level=0,pos=[1,1],revision=0,used=[]))
    level=d['level']
    if 'pending' in d or level>=3 or d['revision']!=a.get('revision'):raise ValueError()
    road,items=layout(z,level)
    x,y=d['pos'];dx,dy=DIRECTIONS[direction];u,w=x+dx,y+dy
    if (u,w) not in road:raise ValueError()
    realm.tick(s,'depth',.18)
    code=w*17+u;kind=items.get((u,w)) if code not in d['used'] else None
    d['revision']+=1
    d['report']='Тропа ведёт '+SIDES[direction]+'.'
    if kind:
        if kind=='event':
            d['pending']=random.SystemRandom().randrange(50)
            d['report']='Ты нашёл скрытый проход.'
        elif kind=='rock':
            if s['energy']<3:raise ValueError()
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
        d['used'].append(code)
    d['pos']=[u,w]
    if (u,w)==(15,15):
        d.update(level=level+1,pos=[1,1],used=[],report='Следующая лестница на юго-востоке.')
        s['xp']+=30;s['essence']+=2;v['supplies']+=6
        realm.learn(s,'scout')
        realm.note(s,'depth',z,TITLES[level]+' · +30 опыта, +2 эссенции, +6 припасов',dict(level=level),xp=30)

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
        or not s['hp'] or s['hunts']['run'] or s['echo'] or s['embers']['lane'] is not None
        or not realm.near(s,*hearth.site(z)) or type(a.get('accept'))!=bool):raise ValueError()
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
