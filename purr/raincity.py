"""One continuous district in Cradle coordinates. Private encounters never move the player."""
import json
from pathlib import Path
from secrets import token_hex

X,Y,W,H=12,10,16,15
NORTH,WEST,SLUICE=(21,10),(12,14),(12,20)
LEVER=(13,20)
SITES={
    'roof':(15,13,'Крыши дозора'),
    'market':(19,18,'Затопленный рынок'),
    'forge':(24,22,'Старая кузница'),
    'merchant':(19,17,'Торговка Рябь'),
    'cache':(20,21,'Тайник под настилом'),
    'sluice':(*LEVER,'Рычаг шлюза'),
    'bazaar_bell':(25,21,'Сердце ливня'),
}
FOES={
    'scout':(15,12,'Жестяной дозорный',20,'scout'),
    'slinger':(16,15,'Кровельный пращник',20,'sling'),
    'eel':(20,20,'Угорь под настилом',27,'eel'),
    'smelter':(23,21,'Шлаковый жук',34,'shell'),
    'siren':(24,14,'Сирена на крыше',42,'siren'),
    'warden':(22,22,'Сторож шлюзов',46,'warden'),
    'storm':(*SITES['bazaar_bell'][:2],'Хозяин чёрного дождя',72,'storm'),
}
MINIS=('siren','warden')
SECTORS={'roof':'Крыши дозора','market':'Затопленный рынок','forge':'Старая кузница'}
ACTIONS=('rain_lever','rain_merchant','rain_cache','rain_engage','rain_turn','rain_leave','rain_choice')

def geometry():
    g={}
    for y in range(Y,Y+H):
        for x in range(X,X+W):
            edge=x in (X,X+W-1) or y in (Y,Y+H-1)
            g[x,y]='#' if edge else 'r' if y<=15 else 'm' if x<=21 else 'f'
    for x,y in ((14,12),(17,12),(17,13),(19,13),(20,13),(22,12),(25,12),(25,13),
                (14,16),(15,16),(17,17),(17,19),(18,20),(21,20),(22,17),(25,17),
                (23,19),(24,19),(26,20),(26,22),(14,22),(16,22),(19,22),(19,23)):
        g[x,y]='b'
    for p in (NORTH,WEST):g[p]='e'
    g[SLUICE]='g'
    for x,y in ((13,14),(14,14),(15,14),(15,15),(16,16),(17,16),(18,16),(19,16),(19,17),
                (19,18),(20,18),(21,18),(22,18),(23,18),(24,18),(24,20),(24,21),(24,22),
                (20,11),(21,11),(21,12),(21,13),(21,14),(20,14),(19,14),(18,14),
                (13,20),(14,20),(15,20),(16,20),(16,21),(17,21),(18,21),(19,21)):
        if g[x,y] not in 'geb':g[x,y]='p'
    for x,y in ((12,13),(11,14),(10,14),(9,14),(11,20),(10,20),(9,20),
                 (21,9),(21,8),(21,7),(20,7),(19,7)):
        if (x,y) not in g:g[x,y]='a'
    return g

GRID=geometry()
RECT=(X,Y,W,H)
CROSSES={NORTH:'Северная лестница',WEST:'Старая арка',SLUICE:'Шлюз'}
def tile(zone,x,y):
    return GRID.get((x,y)) if zone=='cradle' else None

def collision(zone,x,y,gate=False):
    cell=tile(zone,x,y)
    return None if cell is None else cell in '#b' or cell=='g' and not gate

def init(s):
    s.setdefault('rain76',dict(gate=False,entries=[],quarters=[],cache=False,merchant=False,aid=False,
                               won=[],ending='',run=None))
    return s['rain76']

def quarter(s,x=None,y=None):
    if s.get('region')!='cradle':return None
    x=s['x'] if x is None else x;y=s['y'] if y is None else y
    if not (X<=x<X+W and Y<=y<Y+H):return None
    return 'roof' if y<=15 else 'market' if x<=21 else 'forge'

def arrive(s):
    q=quarter(s)
    r=init(s)
    if q is None or not s['hp']:return
    p=s['x'],s['y'];entrance=CROSSES.get(p)
    if entrance and entrance not in r['entries']:
        r['entries'].append(entrance)
        s['events'].append('Город под чёрным дождём · '+entrance)
    if q not in r['quarters']:
        r['quarters'].append(q)
        s['events'].append('Открыт район: '+SECTORS[q])

def close(s,p):
    return abs(s['x']-p[0])+abs(s['y']-p[1])<=1

def error(text):
    raise ValueError('Город: '+text)

MOVES={
    'strike':'Удар',
    'guard':'Блок',
    'left':'Уйти влево',
    'right':'Уйти вправо',
    'counter':'Ответный удар',
}
PATTERNS={
    'scout':('aim','open','aim'),
    'sling':('edge','aim','open'),
    'eel':('middle','edge','aim','open'),
    'shell':('shell','middle','open'),
    'siren':('edge','aim','edge','open'),
    'warden':('shell','wide','aim','open'),
    'storm':('aim','middle','wide','open'),
    'storm2':('edge','wide','middle','aim','open'),
}
WARN={
    'aim':('Выпад в твою клетку','Уйди вбок или поставь блок.',9),
    'open':('Противник открыт','Удар не встретит ответа.',0),
    'edge':('Опасны края','Перейди в центр. На краю блок смягчит удар.',10),
    'middle':('Опасен центр','Уйди на край.',12),
    'shell':('Панцирь сомкнулся','Обычный удар упирается в панцирь. Пережди или потрать контрудар.',0),
    'wide':('Удар по всему залу','Не уйти вбок. Блок сгладит удар и откроет контратаку.',14),
}

def pattern(m):
    pattern=PATTERNS['storm2' if m['phase']==2 else FOES[m['foe']][4]]
    return pattern[m['beat']%len(pattern)]

def hazard(m):
    p=pattern(m)
    name,hint,damage=WARN[p]
    tiles={'aim':[m['lane']],'edge':[0,2],'middle':[1],'wide':[0,1,2],'open':[],'shell':[]}[p]
    if m['phase']==2:damage+=3 if damage else 0
    return dict(pattern=p,tiles=tiles,label=name,hint=hint,damage=damage)

def start(key):
    return dict(id=token_hex(8),foe=key,max_hp=FOES[key][3],hp=FOES[key][3],hero=46,lane=1,
                charge=False,phase=1,beat=0,rev=0,log='',result='')

def allowed(m,k):
    return bool(not m['result'] and isinstance(k,str) and k in MOVES
                and (k!='counter' or m['charge'])
                and (k!='left' or m['lane']>0) and (k!='right' or m['lane']<2))

def turn(m,k):
    if not allowed(m,k):error('Этот приём сейчас недоступен.')
    f=hazard(m)
    if k=='left':m['lane']-=1
    if k=='right':m['lane']+=1
    down=0
    if k=='strike':down=2 if f['pattern']=='shell' else 10 if f['pattern']=='open' else 7
    if k=='counter':
        down=14;m['charge']=False
    taken=f['damage'] if m['lane'] in f['tiles'] else 0
    if k=='guard' and taken:
        taken=(taken+3)//4;m['charge']=True
    m['hp']=max(0,m['hp']-down)
    m['hero']=max(0,m['hero']-taken)
    m['log']=f'Нанесено: {down} · получено: {taken}'
    m['rev']+=1;m['beat']+=1
    if not m['hero']:m['result']='lost'
    elif not m['hp']:m['result']='won'
    elif m['rev']>=26:m['result']='lost'
    elif m['foe']=='storm' and m['phase']==1 and m['hp']<=36:
        m['phase']=2;m['beat']=0
        m['log']+=' · Вторая фаза: ливень бьёт сильнее.'

def action(s,a):
    r=init(s);kind=a['kind'];m=r['run']
    if not s['hp'] or not quarter(s) or s.get('echo') or s['hunts']['run']:error('Подойди в открытом мире.')
    if m and kind not in ('rain_turn','rain_leave'):error('Сначала закончи поединок.')
    if kind=='rain_lever' and (s['x'],s['y'])!=SLUICE and close(s,LEVER):
        if r['gate']:error('Шлюз уже открыт.')
        r['gate']=True;s['events'].append('Шлюз открыт. Появился прямой путь назад в Колыбель.')
    elif kind=='rain_cache' and close(s,SITES['cache']):
        if r['cache']:error('Тайник уже пуст.')
        r['cache']=True;s['coins']+=12;s['inventory'].append('Лечебная трава')
        s['events'].append('Тайник под настилом · 12 монет и трава.')
    elif kind=='rain_merchant' and close(s,SITES['merchant']):
        if a.get('op')=='talk':
            r['merchant']=True;s['events'].append('Рябь: «Мимо дозора ведёт лестница. Шлюз можно открыть только изнутри».')
        elif a.get('op')=='buy' and r['merchant'] and not r['aid'] and s['coins']>=8:
            r['aid']=True;s['coins']-=8;s['inventory'].append('Зелье восстановления')
            s['events'].append('У Ряби куплено зелье за 8 монет.')
        else:error('Зелье уже куплено, не хватает монет или вы ещё не поговорили.')
    elif kind=='rain_engage':
        key=a.get('foe')
        if not isinstance(key,str) or key not in FOES or key in r['won'] or not close(s,FOES[key]):
            error('Подойди ближе к противнику.')
        if key=='storm' and not all(k in r['won'] for k in MINIS):error('Сначала победи Сирену и Сторожа шлюзов.')
        r['run']=start(key)
    elif kind in ('rain_turn','rain_leave'):
        if not m or a.get('run')!=m['id'] or type(a.get('rev'))!=int or a['rev']!=m['rev']:
            error('Ход уже изменился.')
        if kind=='rain_leave':r['run']=None;return
        turn(m,a.get('move'))
        if m['result']=='won':
            key=m['foe'];r['won'].append(key)
            xp,coins=(25,18) if key in MINIS else (40,28) if key=='storm' else (8,4)
            s['xp']+=xp;s['coins']+=coins
            s['events'].append(FOES[key][2]+f' побеждён · {xp} опыта, {coins} монет.')
    elif kind=='rain_choice' and close(s,SITES['bazaar_bell']):
        v=a.get('value')
        if v not in ('drain','lanterns') or 'storm' not in r['won'] or r['ending']:error('Чашу дождя пока нельзя изменить.')
        r['ending']=v
        s['events'].append('Рынок осушен: открылись сухие мостовые.' if v=='drain' else 'Вода осталась, над рынком зажглись янтарные фонари.')
    else:error('Подойди к нужной точке.')

def view(s):
    r=init(s)
    m=r['run']
    run=dict(m,forecast=hazard(m),moves=[dict(key=k,label=v,allowed=allowed(m,k)) for k,v in MOVES.items()],
             name=FOES[m['foe']][2]) if m else None
    return dict(r,run=run,quarter=quarter(s),label=SECTORS.get(quarter(s)))

def export():
    items={'tiles':[[x,y,k] for (x,y),k in GRID.items()],'rect':RECT,'sites':SITES,'foes':FOES,
           'entries':{'north':NORTH,'west':WEST,'gate':SLUICE},'sectors':SECTORS}
    return 'const rainMap76='+json.dumps(items,ensure_ascii=False,separators=(',',':'))+';\n'

if __name__=='__main__':Path('ember/rain-map.js').write_text(export())
