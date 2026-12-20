"""Rain City field journal, Pushok's trails, and PvE-only two-piece sets."""
from secrets import token_hex

FORGE=(24,22)
TRAILS={
    'roof':('Медный след',(
        (15,13,'Вышка дозора','Пушок нашёл медную стружку. Ищи вторую метку у северной лестницы.'),
        (21,12,'Водосток','По стружке видно: кто-то потащил детали через крышу к Сирене.'),
        (24,14,'Крыша Сирены','Пушок нашёл чертёж медного ремня.'))),
    'market':('След под водой',(
        (19,17,'Лавка Ряби','Пушок заметил масляную плёнку. Она тянется к настилу.'),
        (20,19,'Мокрые доски','Метки на досках идут в сторону старого шлюза.'),
        (22,22,'Опора шлюза','Пушок достал из щели чертёж речной застёжки.'))),
}
SETS={
    'copper':('Медный дозор','Удар по открытому противнику наносит на 4 больше.',(
        ('belt','accessory','Медный ремень','roof','Пройди с Пушком «Медный след».',8),
        ('claw','weapon','Клёпаный коготь','siren','Победи Сирену на крыше.',8))),
    'river':('Речная тень','Если шаг уводит из опасной клетки в безопасную, следующий обычный удар наносит на 5 больше.',(
        ('clip','accessory','Речная застёжка','market','Пройди с Пушком «След под водой».',8),
        ('coat','armor','Плащ тихой воды','warden','Победи Сторожа шлюзов.',8))),
    'forge':('Угольный караул','Блок поглощает ещё до 2 урона; следующий контрудар наносит на 3 больше.',(
        ('shell','armor','Угольный панцирь','exp','Забери награду за любой маршрут в Насосной.',8),
        ('hammer','weapon','Шлаковый молот','smelter','Победи шлакового жука.',8))),
}
ACTIONS=('gear78_scout','gear78_craft','gear78_equip')
PIECES={piece[0]:(key,piece) for key,(_,_,pieces) in SETS.items() for piece in pieces}

def state(s):
    return s.setdefault('rain78',{'scouts':{},'crafted':{}})

def near(s,point):
    return abs(s['x']-point[0])+abs(s['y']-point[1])<=1

def source(s,k):
    if k in TRAILS:return state(s)['scouts'].get(k,0)>=len(TRAILS[k][1])
    if k=='exp':return bool(s.get('rain_exp77_awards'))
    return k in s['rain76']['won']

def active(s):
    equipped=s.get('equipped_loot',{})
    valid={item['id'] for item in s.get('loot',[]) if equipped.get(item['slot'])==item['id']}
    craft=state(s)['crafted']
    return next((k for k,(_,_,p) in SETS.items() if all(craft.get(i[0]) in valid for i in p)),None)

def view(s):
    st=state(s)
    trails=[]
    for key,(title,points) in TRAILS.items():
        step=st['scouts'].get(key,0)
        lines=points[min(step,len(points)-1)]
        trails.append(dict(key=key,title=title,step=step,total=len(points),point=lines[:2],
                           landmark=lines[2],near=near(s,lines),report=points[step-1][3] if step else ''))
    owned={item['id']:item for item in s['loot']}
    rows=[]
    for key,(name,detail,pieces) in SETS.items():
        items=[]
        for pk,slot,label,src,clue,cost in pieces:
            i=st['crafted'].get(pk)
            items.append(dict(key=pk,name=label,slot=slot,clue=clue,cost=cost,
                              state='equipped' if i in owned and s['equipped_loot'].get(slot)==i else
                              'owned' if i in owned else 'ready' if source(s,src) else 'locked'))
        rows.append(dict(key=key,name=name,detail=detail,items=items))
    return dict(trails=trails,sets=rows,forge=FORGE,near_forge=near(s,FORGE),active=active(s))

def act(s,a):
    st=state(s);kind=a['kind'];k=a.get('key')
    if not isinstance(k,str):raise ValueError('Выбери маршрут или чертёж.')
    if kind=='gear78_scout':
        if k not in TRAILS:raise ValueError('Нет такого маршрута.')
        _,points=TRAILS[k];step=st['scouts'].get(k,0)
        if step>=len(points):raise ValueError('Пушок уже обследовал этот маршрут.')
        point=points[step]
        if not near(s,point):raise ValueError('Подойди к следующей отметке Пушка.')
        st['scouts'][k]=step+1
        s['events'].append(point[3]);return
    if k not in PIECES:raise ValueError('Нет такого чертежа.')
    group,(_,slot,label,src,_,cost)=PIECES[k]
    item_id=st['crafted'].get(k)
    if kind=='gear78_equip':
        if not item_id or not any(i['id']==item_id and i['slot']==slot for i in s['loot']):
            raise ValueError('Сначала выкуй эту вещь.')
        s['equipped_loot'][slot]=item_id
        s['events'].append('Надето: '+label);return
    if not near(s,FORGE):raise ValueError('Подойди к Старой кузнице.')
    if item_id:raise ValueError('Эта вещь уже выкована.')
    if not source(s,src):raise ValueError('Чертёж ещё не найден.')
    if s['coins']<cost or len(s['loot'])>=100:raise ValueError('Нужно место в сумке и монеты.')
    item_id=token_hex(8)
    st['crafted'][k]=item_id
    s['loot'].append(dict(id=item_id,slot=slot,name=label,set=SETS[group][0],rarity='Редкий',
                         bonus=0,value=0,crafted='rain78:'+k,tactical78=group))
    s['craft']+=1;s['coins']-=cost;s['events'].append('Выковано: '+label)

def modify(m,move,pattern,from_lane,unsafe,down,taken):
    """Apply one snapshotted set; never called by either PvP system."""
    key=m.get('gear78')
    if key=='copper' and move=='strike' and pattern=='open':return down+4,taken,'Медный дозор +4'
    if key=='river':
        if move in ('left','right') and from_lane in unsafe and m['lane'] not in unsafe:
            m['river_ready']=True
            return down,taken,'Речная тень: удар заряжен'
        if move=='strike' and m.pop('river_ready',False):return down+5,taken,'Речная тень +5'
    if key=='forge' and move=='guard' and taken:return down,max(0,taken-2),'Угольный караул: блок'
    if key=='forge' and move=='counter':return down+3,taken,'Угольный караул +3'
    return down,taken,''
