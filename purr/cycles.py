"""The Bell Archive. All changes share the player's database transaction."""
import secrets
import time
import realm, lineage

STATS=('force','heart','guard','tempo','luck','fang','mend','find')
MODES=('tower','gold','xp','forge','evolve')
RANKS=('Обычный','Необычный','Редкий','Эпический','Легендарный','Мифический')
ENDINGS=('Хранитель огня','Последняя весна','Город многих жизней','Тринадцатый голос')
def init(s):
    if 'bell' not in s:
        s['bell']=dict(version=1,rev=0,life=1,legacy=[],marks={},ending='',dust=36,
            stats=dict.fromkeys(STATS,0),seen=int(time.time()),bank=0,seconds=0,
            draws=0,album=[],floor=0,forms=0,battle=None,report='Архив услышал твои шаги.',wins=0)
    b=s['bell']
    lineage.init(s)
    day=int(time.time()//86400)
    if b.get('day')!=day:b.update(day=day,runs=dict(gold=0,xp=0,forge=0))
    return s

def traits(s):
    b=s['bell'];v=b['stats']
    armor=sum(i['bonus'] for i in realm.gear(s) if i['slot']=='armor')
    blade=sum(i['bonus'] for i in realm.gear(s) if i['slot']!='armor')
    rare=any(i.get('rarity') in RANKS[2:] for i in realm.gear(s))
    hybrid=bool(realm.talent(s))
    marks=list(b['marks'].values())
    t=dict(power=13+v['force']+blade+min(25,s['xp']//90)+marks.count(1)+2*b['forms'],
        health=100+v['heart']*4+marks.count(0)*6+5*len(set(b['legacy'])),
        armor=v['guard']//2+armor,delay=max(380,920-v['tempo']*4),
        crit=min(60,5+v['luck']//2),mult=150+v['fang'],heal=v['mend']//4,
        find=v['find'],sweep=rare or hybrid,hybrid=realm.talent(s))
    return lineage.apply(s,t)

def accrue(s,now=None):
    b=s['bell'];now=int(time.time()) if now is None else now
    elapsed=now-b['seen']
    if elapsed<0:return
    b['seen']=now
    # Ignore ordinary gaps between online actions. Never multiply a pending reward on reload.
    if elapsed<120:return
    elapsed=min(elapsed,28800-b['seconds'])
    if elapsed<=0:return
    t=traits(s)
    rate=t['rate']
    b['bank']+=elapsed*rate
    b['seconds']+=elapsed

def price(level,n):
    return n*(2*level+n+7)//2

def upgrade(b,key,count):
    if not isinstance(key,str) or key not in STATS or count not in ('1','10','100','max'):raise ValueError()
    v=b['stats'][key]
    n=100-v if count=='max' else int(count)
    if count=='max':
        while n and price(v,n)>b['dust']:n-=1
    if n<1 or v+n>100:raise ValueError()
    realm.spend(b,'dust',price(v,n))
    b['stats'][key]+=n
    b['report']=f'Улучшено на {n} ур.'

def draw(s,slot,catalog):
    b=s['bell']
    if not isinstance(slot,str) or slot not in catalog or len(s['loot'])>=100:raise ValueError()
    realm.spend(b,'dust',20)
    level=min(5,b['draws']//10)
    r=secrets.randbelow(1000)
    rank=sum(r<n for n in (500+20*level,200+20*level,60,12,2))
    name=secrets.choice(catalog[slot])
    duplicate=name in b['album']
    if duplicate:b['dust']+=4
    else:b['album'].append(name)
    b['draws']+=1
    s['loot'].append(dict(id=secrets.token_hex(8),slot=slot,name=name,set='Звон',rarity=RANKS[rank],
                          bonus=1+2*rank+level//2,value=5+rank*5))
    b['report']=name+' · '+RANKS[rank]+(' · повтор +4 пыли' if duplicate else ' · в коллекции')

def witness(s):
    return next(n for n in realm.PEOPLE if n['zone']==s['region'])
def chapter(s,a):
    b=s['bell'];z=s['region'];m=b['marks'];v=a.get('choice')
    if a.get('zone')!=z or z in m or type(v)!=int or v not in (0,1,2):raise ValueError()
    if z!='cradle' and 'cradle' not in m:raise ValueError()
    if z=='ascended' and len(m)!=11:raise ValueError()
    n=witness(s);key=str(n['id'])
    if v==2 and not confidant(s):raise ValueError()
    delta=(1,-1,2)[v]
    s['ties'][key]=s['ties'].get(key,0)+delta
    s['reputation']+=delta
    m[z]=v
    b['dust']+=12
    b['report']=n['name']+' запомнит это. '+('Память сохранена.','Искра освобождена.','Свидетель разделил ношу.')[v]
    realm.note(s,'bell',n['name'],b['report'],dict(region=z,life=b['life']),decision=v,trust=delta)

def finish(s,a):
    b=s['bell'];m=b['marks'];v=a.get('choice')
    if b['ending'] or len(m)!=12 or type(v)!=int or not 0<=v<=3:raise ValueError()
    if v==2 and list(m.values()).count(2)<3:raise ValueError()
    if v==3 and not (m['cradle']==0 and m['ancient']==2 and s['mercy_marks'] and s['companion']):raise ValueError()
    b['report']=b['ending']=ENDINGS[v]
    b['legacy'].append(b['ending']);b['legacy']=list(dict.fromkeys(b['legacy']))
    realm.note(s,'ending','Архив',b['ending'],dict(life=b['life']),ending=v)

def start(s,mode):
    b=s['bell']
    if mode not in MODES:raise ValueError()
    if b['runs'].get(mode,0)>=5:raise ValueError()
    tier=b['floor']+1 if mode=='tower' else 1+b['forms']*3 if mode=='evolve' else 1+realm.ZONES.index(s['region'])
    if mode=='evolve' and (b['forms']>=3 or len(b['marks'])<2**b['forms']):raise ValueError()
    b['battle']=dict(mode=mode,tier=tier,wave=1,hp=traits(s)['health'],foes=[20+tier*4],turn=0,combo=0)
    b['report']='Первая волна. Перед красной вспышкой ставь блок.'

def strike(s,move):
    b=s['bell'];f=b['battle'];t=traits(s)
    if move not in ('hit','block','sweep') or (move=='sweep' and not t['sweep']):raise ValueError()
    realm.tick(s,'bell',t['delay']/1000)
    f['turn']+=1;heavy=f['turn']%3==0
    f['combo']=0 if move=='block' else f['combo']%3+1
    crit=secrets.randbelow(100)<t['crit']
    hit=t['power']*(t['mult'] if crit else 100)//100
    if f['combo']==3:hit*=2
    if move=='block':hit=t['power']*(2 if heavy else 0)
    if move=='sweep':hit=max(1,hit*3//4)
    for i in range(len(f['foes']) if move=='sweep' else 1):f['foes'][i]-=hit
    f['foes']=[hp for hp in f['foes'] if hp>0]
    hurt=max(1,(6+f['tier']*2)*(3 if heavy else 1)-t['armor'])*len(f['foes']) if move!='block' else (0 if heavy else 3)
    f['hp']=max(0,f['hp']-hurt)
    f.update(dealt=hit,taken=hurt,guarding=move=='block',critical=crit and move!='block')
    b['report']=('Контрудар' if heavy and move=='block' else 'Блок' if move=='block' else 'Крит' if crit else 'Удар')+f' · {hit} урона · получено {hurt}'
    if not f['hp']:
        b.update(battle=None,report='Сон оборвался. Добыча осталась в башне.');return
    if move!='block':f['hp']=min(t['health'],f['hp']+t['heal'])
    if f['foes']:return
    if f['wave']<3:
        f['wave']+=1
        f['foes']=[16+3*f['tier']]*2 if f['wave']==2 else [44+9*f['tier']]
        return
    mode=f['mode'];gain=(6+f['tier'])*(100+t['find'])//100
    if mode=='tower':b['floor']+=1
    if mode=='evolve':b['forms']+=1
    if mode in b['runs']:b['runs'][mode]+=1
    if mode=='forge':gain+=14
    if mode=='gold':s['coins']+=8
    if mode=='xp':s['xp']+=10
    b['dust']+=gain;b['wins']+=1
    b.update(battle=None,report=f'Победа · +{gain} пыли'+dict(gold=' · +8 монет',xp=' · +10 опыта',evolve=' · новая форма').get(mode,''))
    realm.note(s,'trial',mode,b['report'],dict(tier=f['tier']),dust=gain)

def run(s,a,catalog,conn=None):
    b=s['bell'];k=a.get('op')
    if type(a.get('rev'))!=int or a['rev']!=b['rev'] or s['echo'] or s['embers']['lane'] is not None or not s['hp']:raise ValueError()
    if b['battle']:
        if k=='turn':strike(s,a.get('move'))
        elif k=='leave':b.update(battle=None,report='Ты вышел из сна без награды.')
        else:raise ValueError()
    elif k=='watch' and conn is not None:
        import watchfire
        watchfire.help_region(conn,s,a)
    elif k=='claim':
        gain=b['bank']//3600
        if not gain:raise ValueError()
        b.update(bank=b['bank']%3600,seconds=0,dust=b['dust']+gain,report=f'Ночной сбор · +{gain} пыли')
    elif k in ('talent','reset_tree','skin'):lineage.command(s,a)
    elif k=='upgrade':upgrade(b,a.get('stat'),a.get('count'))
    elif k=='draw':draw(s,a.get('slot'),catalog)
    elif k=='story':chapter(s,a)
    elif k=='end':finish(s,a)
    elif k=='again' and b['ending']:
        b.update(life=b['life']+1,marks={},ending='',report='Новый круг. Ты узнал запах дыма.')
    elif k=='start':start(s,a.get('mode'))
    else:raise ValueError()
    b['rev']+=1

# Two distant regions can recognise a choice even without personal trust.
LINKS={
    'ice':('forest',1,'Трое, которых согрели ветки, добрались сюда. Один из них узнал твой след.'),
    'exile':('valley',1,'Ты спрятал нас от переписчика. Теперь я спрячу тебя от караула.'),
    'forbidden':('city',0,'Вдовы нашли твоё имя в книге. Ты заплатил за это утро за сто лет до рождения.'),
    'under':('ruins',0,'На фреске виден шов у твоего уха. Ты первая маска, которую никто не отливал.'),
    'ascended':('ash',1,'Певцы, которых ты отпустил, пришли к колоколу. Теперь за тебя есть кому петь.')
}

def echo_from_past(s):
    link=LINKS.get(s['region'])
    if link and s['bell']['marks'].get(link[0])==link[1]:return link[2]

def confidant(s):
    z=s['region'];key=str(witness(s)['id'])
    return bool(echo_from_past(s) or s['ties'].get(key,0)>0 or z in s['moons'] or
                (z=='ancient' and s['bell']['marks'].get('cradle')==0 and s['mercy_marks']))

def hint(s):
    b=s['bell'];z=s['region']
    if b['ending']:return 'Запись запечатана. В новом круге свидетели узнают тебя.'
    if echo_from_past(s):return echo_from_past(s)
    if z=='ancient' and b['marks'].get('cradle')==0:return 'Сохранённое имя проступает на камне. Слышишь, как Дымок отвечает ему?'
    if z=='ancient':return 'Камень ждёт имени, но ты принёс с собой только жар.'
    if s['ties'].get(str(witness(s)['id']),0)<0:return 'Ты уже стоил мне доверия. Покажи, что видел мой сон.'
    if s['faction']:return 'Знак твоего союза виден издалека. Здесь за него платили кровью.'
    if s['mercy_marks'] and s['reputation']>=0:return 'Звери, которых ты отпустил, привели меня сюда.'
    if s['styles'].get('attack',0)>2:return 'Ты привык бить первым. Послушай, как долго потом звенит металл.'
    if len(s['explored'])>4:return 'На твоей шерсти пыль дальних дорог. Где ещё ты слышал звон?'
    return 'Поднеси ухо к камню. Там кто-то дышит.'

def view(s):
    return dict(traits=traits(s),growth=lineage.view(s),third=confidant(s),voice=hint(s),npc=witness(s)['id'])
