"""One map, three ways through the lower canals. Route unlocks are personal."""
import dam82

X,Y,W,H=42,7,10,10
ENTRY=(49,16)
SOUTH=(49,17)
NORTH=(48,7)
TRAIL=((49,14),(49,10))
TUNNEL=(43,11)
STREET=(46,11)
ROOF=(49,11)
MARKET=(49,9)
BOSS=(46,9)
KEY='canal_maw'
FOE=(*BOSS,'Челюсть каналов',58,KEY)
STOCK='Зелье восстановления'
SITES={
    'canal_entry':(*ENTRY,'Вход в Нижние каналы'),
    'canal_street':(*STREET,'Улица фонарей'),
    'canal_roof':(*ROOF,'Крыши водосброса'),
    'canal_tunnel':(*TUNNEL,'Тоннель под каналом'),
    'canal_market':(*MARKET,'Лавка Канатницы'),
    'canal_exit':(*NORTH,'Северная лестница каналов'),
    'canal_track_1':(*TRAIL[0],'След Пушка: медная чешуйка'),
    'canal_track_2':(*TRAIL[1],'След Пушка: гнездо на крыше'),
}
ACTIONS=('canal83_track','canal83_trade')
APPROACHES={
    'front':('В бой с улицы','Полное здоровье босса. Начинает ударом по центру.'),
    'roof':('Зайти с крыши','Ты начинаешь слева, пока тварь отвлечена.'),
    'tunnel':('Ударить из тоннеля','Засада снимает часть здоровья босса, но он сразу бьёт по всему залу.'),
}

def geometry():
    g={(x,y): '#' if x in (X,X+W-1) or y in (Y,Y+H-1) else 'l'
       for x in range(X,X+W) for y in range(Y,Y+H)}
    for x in range(43,51):
        g[x,11]='j'
    for y in range(8,16):
        g[43,y]='i'
        g[49,y]='c'
    g.update({TUNNEL:'v',STREET:'p',ROOF:'c',ENTRY:'e',SOUTH:'e',NORTH:'e',(48,6):'a'})
    return g

def inside(x,y):
    return X<=x<X+W and Y<=y<Y+H

def state(s):
    return s.setdefault('canals83',dict(trail=0,tunnel=False,bought=False))

def on_walk(s):
    if (s['x'],s['y'])==TUNNEL and not state(s)['tunnel']:
        state(s)['tunnel']=True
        s['events'].append('Ты прошёл по тоннелю и заметил подводный лаз в логово.')

def near(s,p):
    return abs(s['x']-p[0])+abs(s['y']-p[1])<=1

def error(message):
    raise ValueError('Город: '+message)

def available(s,water_rev):
    progress=state(s)
    return dict(front=True,roof=progress['trail']==len(TRAIL),tunnel=bool(water_rev and progress['tunnel']))

def market_price(water_rev):
    return 8 if water_rev else 12

def action(conn,s,a):
    progress=state(s)
    if a['kind']=='canal83_track':
        step=progress['trail']
        if step>=len(TRAIL) or type(a.get('step')) is not int or a['step']!=step or not near(s,TRAIL[step]):
            error('Подойди к следующей отметке Пушка.')
        progress['trail']+=1
        s['events'].append(('Пушок нашёл медную чешуйку. След ведёт на крышу.',
                            'Пушок показал, где тварь теряет тебя из виду. Подход с крыши открыт.')[step])
        return
    if conn is None or not near(s,MARKET):
        error('Подойди к Канатнице.')
    price=market_price(dam82.revision(conn))
    if type(a.get('price')) is not int or a['price']!=price:
        error('Поставка изменилась. Сначала проверь новую цену.')
    if progress['bought'] or s['coins']<price:
        error('Товар уже куплен или не хватает монет.')
    progress['bought']=True
    s['coins']-=price
    s['inventory'].append(STOCK)
    s['events'].append(f'Канатница продала зелье за {price} монет.')

def view(s,water_rev):
    return dict(state(s),price=market_price(water_rev),item=STOCK,
                approaches=[dict(key=k,label=label,hint=hint,ready=available(s,water_rev)[k])
                            for k,(label,hint) in APPROACHES.items()])
