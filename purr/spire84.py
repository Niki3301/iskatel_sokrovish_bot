"""Act II: the spire is open to everyone; the signal is a personal story choice."""

X,Y,W,H=41,-5,11,12
ENTRY=(48,6)
NORTH=(47,-5)
WEST=(41,1)
EAST=(51,4)
GUIDE=(48,4)
SUMMIT=(49,-3)
WATCH_FOE='smoke_lurker'
FOE=(45,-1,'Дымный ловчий',39,WATCH_FOE)
CHOICES={
    'lantern':('Фонарщики','Два отражателя: направь свет на жилые кварталы.', '#ffc477'),
    'ferry':('Союз переправ','Сними запасную линзу и подай сигнал ночным караванам.', '#85daca'),
    'watch':('Дозор крыш','Отгони Ловчего, затем подними знак дозора.', '#aac9ff'),
}
STEPS={
    'lantern':('west_mirror','river_mirror'),
    'ferry':('cistern','cradle'),
    'watch':('lurker','flag'),
}
OBJECTIVES={
    'west_mirror':((43,2),'Западный отражатель','Повернуть отражатель к району'),
    'river_mirror':((47,0),'Речной отражатель','Повернуть отражатель к реке'),
    'cistern':((50,2),'Сухая цистерна','Снять запасную линзу'),
    'cradle':((46,-2),'Гнездо линзы','Вставить линзу'),
    'lurker':(FOE[:2],FOE[2],''),
    'flag':((44,-3),'Шток дозора','Поднять знак дозора'),
}
SITES={
    'spire_entry':(*ENTRY,'Вход на Световой шпиль'),
    'spire_guide':(*GUIDE,'Хранительница Нара'),
    'spire_west':(*WEST,'Западный выход со Шпиля'),
    'spire_north':(*NORTH,'Северная терраса'),
    'spire_signal':(*SUMMIT,'Вершина · сигнальный огонь'),
    **{'spire_'+key:(*p,label) for key,(p,label,_) in OBJECTIVES.items() if key!='lurker'},
}
ENDINGS={
    'lantern':('Свет по домам','Огонь разошёлся по кварталам. Нара увидела, как внизу зажглись окна.'),
    'ferry':('Ночная переправа','Первый ночной караван увидел знак с берега и ответил фонарём.'),
    'watch':('Дозор до рассвета','Крыши отозвались тройной вспышкой. Дозор принял смену.'),
}
REACTIONS={
    'lantern':('Зола: «Теперь наши у Старой кузницы видят, куда идти ночью».','Канатница: «После твоего огня улица больше не пустует по ночам».'),
    'ferry':('Зола: «Ночная смена впервые прошла по твоему сигналу».','Канатница: «Линзу видят с моего причала. Караваны знают, где свернуть».'),
    'watch':('Зола: «Твой дозор заранее заметил туман над грузовым обходом».','Канатница: «С крыши предупредили о тумане. Я убрала товар вовремя».'),
}
ACTIONS=('spire84_choose','spire84_task','spire84_light')

def geometry():
    g={(x,y): '#' if x in (X,X+W-1) or y in (Y,Y+H-1) else 's'
       for x in range(X,X+W) for y in range(Y,Y+H)}
    for x,y in ((42,3),(43,3),(45,3),(46,3),(48,1),(49,1),(43,-1),(44,-1),(47,-2),(50,-2)):
        g[x,y]='b'
    for pos in (ENTRY,NORTH,WEST,EAST):
        g[pos]='e'
    for pos in (SUMMIT,(47,-4),(48,-4),(49,-4),(49,-2),(48,-3),(47,-3)):
        g[pos]='q'
    return g

def inside(x,y):
    return X<=x<X+W and Y<=y<Y+H

def state(s):
    return s.setdefault('spire84',dict(faction='',done=[],lit=False))

def near(s,p):
    return abs(s['x']-p[0])+abs(s['y']-p[1])<=1

def error(message):
    raise ValueError('Город: '+message)

def available(s):
    progress=state(s)
    f=progress['faction']
    if not f or progress['lit']:
        return None
    won=s['rain76']['won']
    return next((step for step in STEPS[f]
                 if (WATCH_FOE not in won if step=='lurker' else step not in progress['done'])),None)

def action(s,a):
    progress=state(s);kind=a['kind']
    if progress['lit']:
        error('Сигнальный огонь уже горит.')
    if kind=='spire84_choose':
        key=a.get('faction')
        if not near(s,GUIDE) or progress['faction'] or not isinstance(key,str) or key not in CHOICES:
            error('Выбор доступен один раз у Хранительницы Нары.')
        progress['faction']=key
        s['events'].append(f'Нара записала твой выбор: {CHOICES[key][0]}.')
        return
    if not progress['faction']:
        error('Сначала поговори с Нарой и выбери, кому подать сигнал.')
    step=available(s)
    if kind=='spire84_task':
        if not step or step=='lurker' or a.get('step')!=step or not near(s,OBJECTIVES[step][0]):
            error('Сначала выполни текущую задачу Шпиля.')
        progress['done'].append(step)
        s['events'].append(OBJECTIVES[step][2]+' · готово.')
    elif kind=='spire84_light':
        if step is not None or not near(s,SUMMIT):
            error('Сигнал зажигают с вершины после подготовки.')
        progress['lit']=True
        s['coins']+=18
        s['xp']+=26
        name,story=ENDINGS[progress['faction']]
        s['events'].append(f'Акт II · {name}. {story}')

def history(s):
    if s.get('dam82',{}).get('stage')=='done':
        return 'Нара: «Я видела, как ты вернул плотине ход. Сюда теперь добираются даже ночью».'
    if s.get('depot81',{}).get('cargo')=='delivered':
        return 'Нара: «Зола рассказал о ящике, который ты вернул из Депо».'
    if s.get('canals83',{}).get('trail')==2:
        return 'Нара: «Пушок уже показал тебе крыши каналов. Здесь след ведёт к огню».'
    return 'Нара: «Вода заглушила старый сигнал. Реши, кому первому показать дорогу».'

def signal(s):
    progress=s.get('spire84',{})
    faction=progress.get('faction')
    return dict(faction=faction,color=CHOICES[faction][2]) if progress.get('lit') else None

def view(s):
    progress=state(s);f=progress['faction'];step=available(s)
    ending=ENDINGS[f] if progress['lit'] else None
    line=OBJECTIVES[step] if step else None
    reaction=REACTIONS[f] if ending else ()
    return dict(faction=f,lit=progress['lit'],name=CHOICES[f][0] if f else '',
                color=CHOICES[f][2] if f else '',ending=ending,history=history(s),reactions=reaction,
                choices=[dict(key=k,label=label,hint=hint) for k,(label,hint,_) in CHOICES.items()],
                task=dict(key=step,point=line[0],label=line[1],action=line[2],near=near(s,line[0])) if line else None,
                near_guide=near(s,GUIDE),near_signal=near(s,SUMMIT))
