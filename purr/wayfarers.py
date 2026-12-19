"""Regional encounters. Checkpoint previews are read-only. Actions run in the player transaction."""
import hashlib
import time
import realm
import terrain

PERIOD=360
# Sites stay on walkable cells in all twelve regions, away from story actors.
PLACES={
    'crate':(-3,0),'barrel':(0,5),'inn':(-7,1),'smith':(6,3),
    'cave':(-10,2),'hamlet':(10,-2),'den':(-3,-9)}
STOPS=((-1,5),(5,1),(0,-5),(-8,3),(4,4),(3,-4))
SKIES=('Огни папоротника','Звёздный дождь','Янтарный ветер','Праздник фонарей',
       'Пепельная буря','Северное сияние','Прилив жемчуга','Хрустальный звон',
       'Рыжая пыль','Разрыв тумана','Золотой рассвет','Парад созвездий')
OPTIONS={'crate':('smash',),'barrel':('smash',),'cave':('search','light'),
         'hamlet':('restore','search'),'den':('wake',),'visitor':('help','listen'),
         'merchant':('buy','sell'),'sky':('collect',),'inn':('meal',),'smith':('temper',)}
PERMANENT={'cave','hamlet'}
def schedule(zone,now):
    cycle=int(now//PERIOD)
    seed=hashlib.blake2s(f'{zone}/{cycle}'.encode(),digest_size=4).digest()
    route=sorted(range(len(STOPS)),key=lambda i:(seed[i%4]+41*i)%251)
    places=dict(PLACES,visitor=STOPS[route[0]],sky=STOPS[route[1]])
    if seed[3]%4!=0:places['merchant']=STOPS[route[2]]
    return cycle,places

def night(now):
    hour=(now/60)%24
    return hour>=18 or hour<6

def view(s,now):
    z=s['region']
    cycle,places=schedule(z,now)
    marks=s.get('visits',{}).get(z,{})
    done=[k for k in places if marks.get(k)==(-1 if k in PERMANENT else cycle)]
    return dict(cycle=cycle,end=(cycle+1)*PERIOD,places=places,done=done,
                title=SKIES[realm.ZONES.index(z)],dark=night(now))

def guardian(s,cycle,point):
    import wild
    raid=(s['watch']['raid'] or {}).get('ids',[])
    mob=next((m for m in s['pack'] if m['hp']==m['max'] and not m.get('opener')
        and not m.get('elite') and not m.get('den') and 'breed' in m
        and m['id'] not in raid and wild.distance(s,m)>3 and m['mode']=='roam'),None)
    if not mob:raise ValueError()
    occupied={(m['x'],m['y']) for m in s['pack'] if m['hp']}
    x,y=s['x'],s['y'];z=s['region']
    candidates=[(x+u,y+v) for u,v in wild.DIRECTIONS]
    free=[p for p in candidates if p not in occupied and max(map(abs,p))<=12
          and not terrain.blocked(z,*p) and not wild.safe(z,*p)]
    if not free or wild.safe(z,x,y):raise ValueError()
    tx,ty=min(free,key=lambda p:abs(p[0]-point[0])+abs(p[1]-point[1]))
    hp=64+6*realm.ZONES.index(z)
    mob.update(breed=7,elite=True,name='Хозяин логова',guardian=cycle,x=tx,y=ty,
               hp=hp,max=hp,mode='chase',called=4,strike=0,turn=mob['turn']+1)
    for k in ('stun','broken','territory','retreated','nocturnal'):mob.pop(k,None)

def visit(s,a):
    now=time.time();z=s['region'];data=view(s,now)
    key,op=a.get('site'),a.get('op')
    if (not isinstance(key,str) or key not in data['places'] or op not in OPTIONS[key]
        or a.get('region')!=z or a.get('cycle')!=data['cycle'] or key in data['done']
        or not s['hp'] or s['echo'] or s.get('moon') or s['bell']['battle']
        or s['embers']['lane'] is not None or s['hunts']['run'] or s.get('first_night')=='danger'
        or not realm.near(s,*data['places'][key])):raise ValueError()
    supplies=s['village'];bell=s['bell']
    xp=coins=dust=stock=trust=0
    if key=='den':
        if any(m.get('guardian') is not None and m['hp'] for m in s['pack']):raise ValueError()
        guardian(s,data['cycle'],data['places'][key])
        text='Камни осыпались. Хозяин логова вышел на охоту!'
    elif key=='crate':
        coins,stock=4,1
        text='В щели ящика звякнули монеты'
    elif key=='barrel':
        stock=2;text='В бочке нашлись сушёные ягоды'
    elif key=='merchant':
        if op=='buy':coins,stock=-6,3
        else:coins,stock=5,-3
        text='Караван уходит к перевалу'
    elif key=='visitor':
        if op=='help':
            stock,xp,trust=-1,14,1;text='Путница согрела лапы и пообещала вернуться'
        else:
            xp=6;text='Путница шепчет, что за западной стеной спрятан ход'
    elif key=='sky':
        dust,xp=6,12;text=data['title']+' · собраны осколки'
    elif key=='cave':
        if op=='light':stock,dust,xp=-2,18,24;text='Зажжён маяк в пещере. На стене проступил лунный след'
        else:dust,coins=8,15;text='В нише под корнями нашёлся старый сундук'
    elif key=='hamlet':
        if op=='restore':
            stock,trust,xp=-4,3,30;text='В заброшенных домах снова зажглись окна'
        else:coins,dust=20,5;text='Под досками пустой мельницы спрятан кошель'
    elif key=='inn':
        if s['hp']>=100 and s['energy']>=100:raise ValueError()
        coins=-4;text='Горячий суп · восстановлено до 35 HP и 30 энергии'
    elif key=='smith':
        stock,dust=-3,8;text='Кузнец переплавил старые застёжки'
    if s['coins']+coins<0 or supplies['supplies']+stock<0:raise ValueError()
    if key=='hamlet' and op=='restore':supplies.setdefault('rebuilt',[]).append(z)
    if key=='inn':
        s['hp']=min(100,s['hp']+35);s['energy']=min(100,s['energy']+30)
    s['coins']+=coins;supplies['supplies']+=stock;bell['dust']+=dust
    s['xp']+=xp;s['reputation']+=trust
    s.setdefault('visits',{}).setdefault(z,{})[key]=-1 if key in PERMANENT else data['cycle']
    for n,label in ((coins,'монет'),(stock,'прип.'),(xp,'опыта'),(dust,'пыли'),(trust,'реп.')):
        if n:text+=f' · {n:+} {label}'
    realm.note(s,'journey',key,text,dict(site=key,cycle=data['cycle'],choice=op),
               xp=xp,coins=coins,supplies=stock,dust=dust)
