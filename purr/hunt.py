"""Personal encounters on the existing map, with a reversible patrol swap."""
import resonance,ranges
import secrets
import time
import realm, storage, cycles, fireflies

MEDALS = (
 ('clear',1,'Первая заря'),('clear',5,'Пять рассветов'),('clear',15,'Проводник теней'),
 ('shades',10,'Искра'),('shades',50,'Пепельная буря'),('shades',200,'Легенда троп'),
 ('block',5,'Железная лапа'),('dodge',5,'Легче ветра'),('combo',5,'Третий коготь'),
 ('multihit',3,'Круговая оборона'),('clean',1,'Без царапины'),('spare',5,'Тихий голос'),
 ('zones',3,'Дальние огни'),('zones',12,'На краю мира'),('elite',3,'Громче стаи'),
 ('perfect',1,'Последний шанс'),('record',5,'За первой стеной'),('record',10,'Врата ночи'),
 ('record',25,'В сердце разлома'),('record',50,'Бесстрашный'),('riftboss',3,'Звон победы'))
MEDALS+=tuple(('chain',n,'Ритм охоты ×'+str(n)) for n in ranges.TIERS)
CHAPTERS = (
 ('Зола на лапах','Погаси первые три отголоска у костра','shades',3),
 ('Чужое имя','Одолей вожака третьей волны','clear',1),
 ('Ритм сердца','Заверши три серии из трёх ударов','combo',3),
 ('Волчья клятва','Пощади двух зверей вне испытания','spare',2),
 ('Лискин урок','Ответь блоком на пять атак','block',5),
 ('Двойное эхо','Задень вихрем несколько целей дважды','multihit',2),
 ('За перевалом','Заверши прорыв в двух регионах','zones',2),
 ('Голод стаи','Сразись с тремя вожаками до конца','elite',3),
 ('Перо Мяты','Увернись от пяти атак','dodge',5),
 ('Песня углей','Развей 60 отголосков','shades',60),
 ('Нити памяти','Победи в четырёх разных регионах','zones',4),
 ('Снова дома','Заверши 12 прорывов','clear',12))
LORE=('Мята вычёсывает из твоей шерсти пепел. В нём искрит крошечный колокольчик.',
 'На ободке выгравировано твоё имя. Лиска говорит, что сама хоронила его хозяина.',
 'С каждым третьим ударом колокольчик отвечает вторым сердцебиением.',
 'Отпущенные звери возвращаются ночью и кладут у порога обрывок твоего старого плаща.',
 'Под подкладкой спрятана карта. На ней все дороги сходятся у чёрного костра.',
 'Вихрь сдувает с карты сажу. Один из путей проведён детским почерком.',
 'По обе стороны перевала стоят одинаковые дома. В обоих тебя помнят.',
 'У вожаков под гривой те же колокольчики. Они тоже возвращались.',
 'Ускользнув от когтей, ты слышишь шёпот Мяты. «В этот раз я успела».',
 'Из развеянных теней складывается силуэт котёнка. Он старше тебя на целую жизнь.',
 'Четыре дороги замкнулись в кольцо. Лиска ждёт у того самого огня.',
 'Ты вешаешь колокольчик у двери. Впервые за много жизней он звонит снаружи.')
KINDS=(('Искра пепла',8),('Таранщик',9),('Белая тень',10),('Глашатай',11),
       ('Ловец снов',13),('Осколок ночи',14))
WAVES=((0,2),(1,3,4),(5,0,3))
BOSSES=('Глухой звон','Шептун','Ломатель рун','Смотритель крыш','Пеплопасть','Белый гром',
        'Солёный вой','Клык глубин','Бесприютный','Ловец имён','Первый след','Полночное солнце')

def init(s):
    s.setdefault('hunts',dict(stats={},regions={},medals=[],chapter=0,run=None,serial=0))
    return s

def add(h,key,n=1):
    stats=h['stats']
    stats[key]=stats.get(key,0)+n

def view(s):
    h=s['hunts']
    return dict(medals=MEDALS,chapters=CHAPTERS,story=LORE[:h['chapter']],camps=ranges.CAMPS,beasts=ranges.KINDS)

def wave(s,run,paths):
    z=s['region']
    idx=realm.ZONES.index(z)
    stage=run['wave']
    endless=run.get('endless')
    kinds=secrets.SystemRandom().sample(range(12),min(8,2+stage//2)) if endless else WAVES[stage-1]
    pool=[p for p,d in paths.items() if 1<=d<=4]
    secrets.SystemRandom().shuffle(pool)
    pool.sort(key=lambda p:paths[p])
    if len(pool)<len(kinds):pool.extend(p for p,d in paths.items() if 4<d<=7)
    if len(pool)<len(kinds):raise ValueError()
    team=[]
    for j,k in enumerate(kinds):
        boss=(stage%10==0 and j==0) if endless else (stage==3 and j==2)
        name,slot=KINDS[(k+idx)%len(KINDS)]
        hp=(65 if boss else 12+stage*5+j*3)+idx*4+run['rank']*3
        if endless:hp=(80+stage*3 if boss else 12+stage*2+j*2)+idx*4
        x,y=pool.pop(0 if not j else min(len(pool)-1,3))
        team.append(dict(id=secrets.token_hex(6),name=BOSSES[idx] if boss else name,
             shade=True,elite=boss,slot=11 if boss else slot,x=x,y=y,hp=hp,max=hp,
             mode='chase',strike=0,turn=0,beat=0))
    if endless and stage>=4:
        for j,m in enumerate(team):
            if m['elite']:continue
            n=(stage*3+j+idx)%len(ranges.KINDS)
            name,art,_,trait,_=ranges.KINDS[n]
            m.update(name=name,art=art,trait=trait)
    resonance.setup(s,run,team,paths)
    s.update(pack=team,wild_at=time.time()+.7)

def stop(s,reason):
    h=s['hunts']
    run=h['run']
    if not run:return
    if run.get('endless'):
        reason=f"Разлом · {run['won']} волн · +{run['total']} пыли · +{run['supplies']} припасов"
    if run['zone']==s['region']:
        s.update(pack=run['patrol'],wild_at=time.time()+2)
        for m in s['pack']:
            if m['hp']:m.update(mode='roam',strike=0)
    h.update(run=None,report=reason)
    s['events'].append(reason)

def command(s,a,paths):
    h=s['hunts']
    k=a['kind']
    if k=='hunt_reward':
        i=a.get('index')
        if type(i)!=int or i<0:raise ValueError()
        if a.get('book')=='medals' and i<len(MEDALS) and i not in h['medals']:
            key,n,label=MEDALS[i]
            if h['stats'].get(key,0)<n:raise ValueError()
            h['medals'].append(i)
            s['bell']['dust']+=8
            realm.note(s,k,label,label+' · +8 пыли',dict(index=i),dust=8)
        elif a.get('book')=='chapter' and i==h['chapter'] and i<len(CHAPTERS):
            title,_,key,n=CHAPTERS[i]
            if h['stats'].get(key,0)<n:raise ValueError()
            h['chapter']+=1
            s['coins']+=15
            realm.note(s,k,title,LORE[i]+' · +15 монет',dict(index=i),coins=15)
        else:raise ValueError()
        return
    if a.get('serial')!=h['serial']:raise ValueError()
    if k=='hunt_pick':
        run=h['run'];key=a.get('key')
        if (not paths or not run or not run.get('options') or key not in run['options']
            or a.get('wave')!=run['wave']):raise ValueError()
        run['buffs'][key]=run['buffs'].get(key,0)+1
        if key=='bloom':s['hp']=min(100,s['hp']+30)
        run.update(options=[],wave=run['wave']+1)
        wave(s,run,paths)
        return
    if k=='hunt_stop':
        if not h['run']:raise ValueError()
        stop(s,'Прорыв прерван · добыча за волны осталась у тебя')
        return
    if (h['run'] or not paths or not s['hp'] or s['echo'] or s.get('first_night')=='danger'
        or s['embers']['lane'] is not None or s['bell']['battle']):raise ValueError()
    realm.tick(s,'hunt',5)
    z=s['region']
    h['serial']+=1
    h['report']=''
    run=dict(zone=z,wave=1,patrol=s['pack'],rank=min(8,h['regions'].get(z,0)),clean=True)
    if a.get('mode')=='rift':
        run.update(endless=True,options=[],buffs={},won=0,total=0,supplies=0)
    h['run']=run
    wave(s,run,paths)

def after(s,k,old,paths):
    h=s['hunts']
    run=h['run']
    if k.startswith('wild_') and k!='wild_windup':
        hit=s.get('wild_hit') or {}
        if hit.get('combo')==3:add(h,'combo')
        if hit.get('splash'):add(h,'multihit')
        if k in ('wild_dodge','wild_block','wild_spare'):add(h,k[5:])
    if not s['hp'] or old['region']!=s['region'] or k in ('rest','return_home'):
        h.pop('chain',None)
    if not run:return
    if s['hp']<old['hp']:run['clean']=False
    if not s['hp'] or s['region']!=run['zone'] or k in ('return_home','rest','moon_start','ember_start') or not paths:
        stop(s,'Прорыв окончен · стая отступила')
        return
    if run.get('options'):return
    if not any(m['hp'] for m in s['pack']):
        stage=run['wave']
        s['energy']=min(100,s['energy']+8)
        if run.get('endless'):
            finish_stage(s,run,paths)
            return
        s['village']['supplies']+=1
        s['village']['bond']+=1
        s['xp']+=4*stage
        if stage<3:
            run['wave']+=1
            wave(s,run,paths)
            return
        add(h,'clear')
        if run['clean']:add(h,'clean')
        if s['hp']<=20:add(h,'perfect')
        z=s['region']
        h['regions'][z]=h['regions'].get(z,0)+1
        h['stats']['zones']=len(h['regions'])
        amount=8+run['rank']
        s['bell']['dust']+=amount
        stop(s,f'Прорыв пройден · +{amount} пыли · +24 опыта за волны')
        realm.note(s,'breakthrough',BOSSES[realm.ZONES.index(z)],h['report'],dict(region=z),dust=amount)

def finish_stage(s,r,paths):
    h=s['hunts'];stage=r['wave'];boss=stage%10==0
    add(h,'waves')
    s['lantern']['points']=min(fireflies.LEVELS[-1],s['lantern']['points']+3)
    h['stats']['record']=max(stage,h['stats'].get('record',0))
    dust=10 if boss else 2
    goods=1+int(stage%3==0)
    s['bell']['dust']+=dust;s['xp']+=6+(14 if boss else 0)
    s['village']['supplies']+=goods
    s['village']['bond']+=1
    r['won']=stage;r['total']+=dust;r['supplies']+=goods
    s['hp']=min(100,s['hp']+r['buffs'].get('well',0)*5+s['bell']['stats']['mend']//6)
    r['drop']=''
    if boss:
        add(h,'riftboss')
        s['essence']+=2
        if len(s['loot'])<100:
            slot=secrets.choice(tuple(storage.catalog))
            name=secrets.choice(storage.catalog[slot])
            rank=min(4,2+stage//30)
            s['loot'].append(dict(id=secrets.token_hex(8),slot=slot,name=name,set='Разлом',
                rarity=cycles.RANKS[rank],bonus=1+rank*2,value=5+rank*5))
            r['drop']=name+' · '+cycles.RANKS[rank]
        else:
            s['essence']+=4;r['drop']='Рюкзак полон · +4 эссенции'
        realm.note(s,'rift',s['region'],r['drop'],dict(wave=stage),essence=2)
    if stage%3==1 or boss:
        r['options']=secrets.SystemRandom().sample(['claw','shell','well','charge','bloom','spark'],3)
        return
    r['wave']+=1
    wave(s,r,paths)

def strike(s,m,damage):
    r=s['hunts']['run']
    if not r or not r.get('endless') or not damage:return damage
    b=r['buffs'];v=s['bell']['stats']
    damage+=4*b.get('claw',0)+v['force']//4
    if m['turn']%3==0:damage+=12*b.get('charge',0)
    if secrets.randbelow(100)<min(65,5+v['luck']//2+12*b.get('spark',0)):
        s['wild_hit']['critical']=True
        damage+=damage*(50+v['fang'])//100
    s['wild_hit']['damage']=damage
    return damage
