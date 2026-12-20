"""Supply run to the dam. Cargo belongs to the hero; the water belongs to the world."""
X, Y, W, H = 42, 17, 10, 10
DEPOT_EXIT = (41,21)
RELAY = (43,21)
WINCH = (44,23)
BRIDGE = (46,18)
FORD = (46,22)
FAR_BANK = (49,22)
SITES = {
    'dam_relay': (*RELAY, 'Караванный пост'),
    'dam_winch': (*WINCH, 'Мастер у плотины'),
    'dam_bridge': (*BRIDGE, 'Верхний мост'),
    'dam_ford': (*FORD, 'Нижний брод'),
    'dam_bank': (*FAR_BANK, 'Дальний берег'),
}
ACTIONS = ('dam82_accept', 'dam82_relay', 'dam82_finish')
STAGES = ('none','loaded','checked','done')

def geometry():
    g = {(x,y): '#' if x in (X,X+W-1) or y in (Y,Y+H-1) else 'k'
         for x in range(X,X+W) for y in range(Y,Y+H)}
    for x in range(45,48):
        for y in range(19,26):
            g[x,y]='v' if y==22 else 'j'
        g[x,18]='h'
    # Keep the old south-bank pocket reachable behind the dam perimeter.
    g.update({(45,27):'a',(40,21):'e',DEPOT_EXIT:'e',(42,21):'e',(43,26):'e'})
    return g

def inside(x,y):
    return X<=x<X+W and Y<=y<Y+H

def state(s):
    return s.setdefault('dam82', {'stage':'none'})

def revision(conn):
    if conn is None:
        return 0
    row=conn.execute('SELECT revision FROM dam_water WHERE id=1').fetchone()
    return row[0] if row else 0

def view(s,rev):
    return dict(stage=state(s)['stage'],revision=rev,water='low' if rev else 'high')

def error(message):
    raise ValueError('Город: '+message)

def action(conn,s,kind):
    if conn is None:
        error('Караван ждёт связи с миром.')
    point={'dam82_accept':(25,22),'dam82_relay':RELAY,'dam82_finish':WINCH}[kind]
    if abs(s['x']-point[0])+abs(s['y']-point[1])>1:
        error('Подойди к отметке каравана.')
    trip=state(s)
    if kind=='dam82_accept':
        if trip['stage']!='none' or s.get('depot81',{}).get('cargo')!='delivered':
            error('Сначала верни Золе ящик из Депо.')
        trip['stage']='loaded'
        s['events'].append('Запчасти у тебя. Проведи караван через Депо и отметь груз на посту.')
    elif kind=='dam82_relay':
        if trip['stage']!='loaded':
            error('На посту отмечают только груз, выданный Золой.')
        trip['stage']='checked'
        s['events'].append('Груз проверен. Мастер ждёт запчасти у лебёдки.')
    else:
        if trip['stage']!='checked':
            error('Нужны запчасти с отметкой караванного поста.')
        # The world transition and personal reward commit with the same player update.
        first=conn.execute('INSERT INTO dam_water(id,revision) VALUES (1,1) ON CONFLICT(id) DO NOTHING').rowcount==1
        trip['stage']='done'
        s['coins']+=20
        s['xp']+=24
        s['events'].append(('Плотина отремонтирована: вода спала, нижний брод открыт для всех.'
                            if first else 'Мастер принял запасные детали. Нижний брод остаётся открыт для всех.')
                           +' Награда: 20 монет и 24 опыта.')
