"""Settlement and field memories, resolved inside the player transaction."""

import time
import realm, letters, forgepath

TALES=(
 ('Сад без весны','В дупле спит семечко последней яблони. Лиска просила оставить его для голодной зимы.','У костра уже всходит первый росток.','Дети будут делить последнее яблоко.'),
 ('Забытый хор','Голоса заблудившихся котят живут в коре. Ива может позвать их домой.','Из чащи тянется цепочка мокрых следов.','Лес замолчал. В твоей сумке кто-то тихонько поёт.'),
 ('Карта когтей','На обломке кости вырезан путь через оползень. Проводники берут за него плату.','На перевале ставят указатели.','Свиток собирает монеты с тех, кто ещё помнит дорогу.'),
 ('Небесный мост','Под черепицей лежит план подвесного моста. Воры тоже умеют читать.','Теперь лекарь успевает к больным до заката.','Ночью Марс опять вытаскивал котят из канавы.'),
 ('Дождь из угля','В горячем пепле блестит фильтр для колодца. Рута три дня не пила.','Над котелками впервые поднимается чистый пар.','Рута увела караван за водой.'),
 ('Два солнца','В толще льда горит осколок лета. Иней мечтает обогреть им приют.','На окнах приюта растаял лёд.','До весны все спят в одной комнате.'),
 ('Глоток воздуха','Пузырь воздуха застрял в раковине. Пена слышит в ней дыхание ныряльщика.','На рассвете море вернуло лодку с живым гребцом.','На пустой пристани Пена зажигает фонарь.'),
 ('Стук в глубине','За завалом стучат трижды. Только резонатор ответит шахтёрам.','Кремень вернулся с братьями и седой прядью.','Стук стих. Кремень копает в одиночку.'),
 ('Список имён','У заставы зарыта печать, которой можно вернуть изгнанникам имена.','Вей переписывает книгу жителей.','Вей сжёг пустую книгу.'),
 ('Маска тишины','За маской прячется заразный сон. Сажа хочет изучить лекарство.','Сажа научилась будить спящих по имени.','Дозорные спят по очереди.'),
 ('Память камня','Плита помнит город до первого разрушения. Аврелий узнаёт свой дом.','На площади читают имена погибших.','Аврелий рисует город по памяти.'),
 ('Тринадцатая тень','Зеркало отражает тебя до перерождения. Астра протягивает лапу.','В отражении рядом с тобой теперь целая деревня.','Из зеркала глядит котёнок с твоими глазами.'))
BUILDINGS={'farm':('Сад','Запасы каждые 15 минут, до 8 часов'),
           'forge':('Кузница','Улучшение экипировки за эссенцию и запасы'),
           'nest':('Питомник','Путешествия Пушка за материалами'),
           'lab':('Травная лавка','Варка зелий из местных материалов'),
           'house':('Дом','Приглашение жителей и бонус к урожаю')}
SPOTS=((-3,2),(4,-4),(3,4),(-2,-4))
CARE_WAIT=15*60

def companion(v):
    care=v.get('care',{})
    pet,play=care.get('pet',0),care.get('play',0)
    habit='scout' if play>=3 and play>pet else 'home' if pet>=3 and pet>=play else ''
    return dict(ready=care.get('next',0),habit=habit)

def init(s):
    s.setdefault('village',dict(rev=0,supplies=4,levels={},choices={},friends=[],bond=0,
        field=0,trip=None,report='Четыре связки припасов уцелели после пожара.'))
    letters.init(s['village'])
    forgepath.migrate(s)
    return s

def site(z):
    i=realm.ZONES.index(z)
    return SPOTS[i%4]

def yield_now(v,now):
    level=v['levels'].get('farm',0)
    ticks=min(32,max(0,now-v['field'])//900) if level else 0
    return ticks*(level+len(v['friends'])+letters.garden(v))

def view(s):
    z=s['region'];v=s['village'];now=int(time.time())
    n=next(n for n in realm.PEOPLE if n['zone']==z)
    i=realm.ZONES.index(z)
    memories=[(TALES[realm.ZONES.index(zone)][0],TALES[realm.ZONES.index(zone)][2+choice]) for zone,choice in v['choices'].items()]
    guests=[next(p['name'] for p in realm.PEOPLE if p['zone']==region) for region in v['friends']]
    delivered=[(TALES[realm.ZONES.index(zone)][0],letters.MAIL[realm.ZONES.index(zone)][3 if dest=='home' else 4])
               for zone,dest in v['letters'].items() if dest!='carry']
    return dict(delivered=delivered,mail=letters.view(s),bonded=bonded(s),form=form(s),memories=memories,guests=guests,spot=site(z),tale=TALES[i],host=n['name'],trust=s['ties'].get(str(n['id']),0),
                material=realm.WORLD['materials'][i],plans=BUILDINGS,recipes=forgepath.view(s),forge_set=forgepath.SET,now=now,harvest=yield_now(v,now),companion=companion(v))

def run(s,a):
    v=s['village'];z=s['region'];k=a.get('op');levels=v['levels'];now=int(time.time())
    if (a.get('rev')!=v['rev'] or a.get('zone')!=z or not s['hp'] or s['hunts']['run']
        or s.get('first_night')=='danger' or s['echo'] or s['bell']['battle'] or s['embers']['lane'] is not None):raise ValueError()
    n=next(n for n in realm.PEOPLE if n['zone']==z)
    key=str(n['id']);name=n['name'];place='Костёр'
    if k=='discover':
        choice=a.get('choice')
        if type(choice)!=int or choice not in (0,1) or z in v['choices'] or not realm.near(s,*site(z)):raise ValueError()
        v['choices'][z]=choice
        delta=-1 if choice else 2
        s['ties'][key]=s['ties'].get(key,0)+delta
        s['reputation']+=delta
        s['stock'][z]=s['stock'].get(z,0)+(3 if choice else 1)
        v['supplies']+=6 if choice else 3
        v['bond']+=2
        s['xp']+=18
        place=name
        realm.learn(s,'leave' if choice else 'help')
        report=TALES[realm.ZONES.index(z)][2+choice]+forgepath.claim(s,'field')
    elif k in ('read','deliver'):
        if k=='deliver' and a.get('dest')=='home' and levels.get('farm') and letters.garden(v)<3:
            accrued=yield_now(v,now)
        else:accrued=None
        report=letters.run(s,a,key)
        if accrued is not None:
            v['supplies']+=accrued;v['field']=now
        place=name if a.get('dest')!='bee' else 'Пушок'
    elif not realm.near(s,0,0):raise ValueError()
    elif k=='build':
        b=a.get('building')
        if not isinstance(b,str) or b not in BUILDINGS:raise ValueError()
        level=levels.get(b,0)
        if level>=3:raise ValueError()
        realm.spend(v,'supplies',3*(level+1))
        if b=='farm':
            v['supplies']+=yield_now(v,now)
            v['field']=now
        levels[b]=level+1
        report=f'{BUILDINGS[b][0]} · уровень {level+1}'
        realm.learn(s,'make')
    elif k=='harvest':
        qty=yield_now(v,now)
        if not qty:raise ValueError()
        v['field']=now-(now-v['field'])%900
        v['supplies']+=qty
        report=f'Урожай · +{qty} припасов'
    elif k=='invite':
        if (z in v['friends'] or levels.get('house',0)<=len(v['friends'])
            or s['ties'].get(key,0)<1 or z not in v['choices']):raise ValueError()
        if levels.get('farm'):
            v['supplies']+=yield_now(v,now);v['field']=now
        v['friends'].append(z)
        report=name+' помогает в саду. +1 припас за сбор каждые 15 минут.'
    elif k=='brew':
        if not levels.get('lab'):raise ValueError()
        realm.spend(s['stock'],z,1)
        s['inventory'].extend(['Зелье восстановления']*levels['lab'])
        report='Зелье восстановления ×'+str(levels['lab'])
        s['craft']+=1
    elif k=='craft_trophy':
        report=forgepath.craft(s,a.get('recipe'))
    elif k=='temper':
        item=next((i for i in s['loot'] if i['id']==a.get('item')),None)
        if not item or item.get('temper',0)>=levels.get('forge',0):raise ValueError()
        price=item.get('temper',0)+1
        if s['essence']<price or v['supplies']<2:raise ValueError()
        realm.spend(s,'essence',price);realm.spend(v,'supplies',2)
        item['temper']=price;item['bonus']+=1
        report=item['name']+' · закалка +'+str(price)
        s['craft']+=1
    elif k=='send':
        if v['trip'] or not levels.get('nest') or not bonded(s):raise ValueError()
        extra=int(companion(v)['habit']=='scout')
        v['trip']=dict(zone=z,end=now+300,amount=levels['nest']+form(s)+extra)
        report='Пушок отправился за материалами на пять минут.'
    elif k=='collect':
        trip=v['trip']
        if not trip or now<trip['end']:raise ValueError()
        zone=trip['zone'];amount=trip['amount']
        s['stock'][zone]=s['stock'].get(zone,0)+amount
        v['supplies']+=amount;v['bond']+=3;v['trip']=None
        report=f'Пушок вернулся! Материалы ×{amount}, припасы ×{amount}.'
    elif k=='feed':
        if not bonded(s) or v['trip']:raise ValueError()
        realm.spend(s['stock'],'fish',1);v['bond']+=4
        report='Пушок довольно жужжит. Дружба +4.'
    elif k in ('pet','play'):
        care=v.get('care',{})
        if not bonded(s) or v['trip'] or now<care.get('next',0):raise ValueError()
        if k=='play':realm.spend(s,'energy',3)
        care[k]=min(99,care.get(k,0)+1)
        care['next']=now+CARE_WAIT
        v['care']=care
        v['bond']+=2
        name='Догнал огонёк' if k=='play' else 'Пригрелся у лапы'
        if companion(v)['habit']=='home':s['hp']=min(100,s['hp']+4)
        report='Пушок: '+name.lower()+' · дружба +2.'
        place='Пушок'
    else:raise ValueError()
    v['rev']+=1;v['report']=report
    realm.note(s,'village',place,report,dict(op=k,region=z),revision=v['rev'],choice=v['choices'].get(z))

def bonded(s):
    return s['hunts']['stats'].get('shades',0)>=2 or bool(s['village']['choices'])

def form(s):
    bond=s['village']['bond']
    return 1+int(bond>=10)+int(bond>=30)
