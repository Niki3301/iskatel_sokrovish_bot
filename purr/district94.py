"""One caravan, three routes and mutually exclusive, persistent local outcomes."""
SITES={
    'lantern_board':(18,18,'Караван у Медных фонарей'),
    'lantern_cart':(20,18,'Застрявшая телега'),
    'lantern_roof':(18,14,'Дозорный колокол'),
    'lantern_roof_end':(21,12,'Ворота на крыше'),
    'lantern_tunnel':(16,21,'Спуск к тоннелю'),
    'lantern_tunnel_end':(20,22,'Нижний затвор'),
    'lantern_ferry_west':(19,21,'Пристань у затвора'),
    'lantern_ferry_east':(24,20,'Пристань у кузницы'),
}
ACTIONS=('lantern94_choose','lantern94_act','lantern94_reset','lantern94_use')
FERRY=('lantern_ferry_west','lantern_ferry_east')
HERB_PRICE=5
ROUTES={
    'street':('Улица · прикрыть караван','Лавки снова откроются.'),
    'roof':('Крыши · поднять дозор','У лестницы загорится сигнальный огонь.'),
    'tunnel':('Тоннель · пустить воду','У старого причала появится переправа.'),
}
STEPS={
 'street':(
     ('lantern_cart','Налётчик заносит крюк. Уходить нельзя: за тобой телега.',('Прикрыть телегу','Ударить первым'),0),
     ('lantern_cart','Крюк застрял в ободе. Ударь, пока налётчик открыт.',('Прикрыть телегу','Ответить ударом'),1),
     ('lantern_cart','Дорога чиста, но колесо зажато. Вытащи телегу.',('Расчистить путь','Вытолкнуть телегу'),1),
 ),
 'roof':(
     ('lantern_roof','На меди выбито: «Громкий зов выдаст караван. Ответ дозора — короткий звон».',('Короткий звон','Длинный звон'),0),
     ('lantern_roof_end','Дозор ответил двумя вспышками. Подними засов, чтобы пропустить груз.',('Задвинуть засов','Поднять засов'),1),
 ),
 'tunnel':(
     ('lantern_tunnel','Пока малый канал закрыт, большой рычаг сорвёт напором.',('Большой рычаг','Открыть малый канал'),1),
     ('lantern_tunnel_end','Поплавок опустился. Теперь можно поднять нижний затвор.',('Поднять нижний затвор','Снова закрыть малый канал'),0),
 ),
}
OUTCOMES={
    'street':('Рынок открыт','Рябь зажгла три фонаря. У телеги продают лечебную траву.'),
    'roof':('Дозор поднят','У крыши горит сигнальный огонь. Караван проходит под охраной.'),
    'tunnel':('Переправа открыта','У нижнего затвора появилась лодка. Она ходит до кузницы и обратно.'),
}
def state(s):
    return s.setdefault('lantern94',{'route':None,'step':0,'rev':0,'outcome':None})

def near(s,point):
    x,y,_=SITES[point]
    return s.get('region')=='cradle' and abs(s['x']-x)+abs(s['y']-y)<=1

def error(hint):
    raise ValueError('Медные фонари: '+hint)

def service(s,p):
    if p['outcome']=='street':
        point='lantern_cart'
        return dict(kind='market',point=point,near=near(s,point),price=HERB_PRICE,sold=bool(p.get('herb_bought')))
    if p['outcome']=='tunnel':
        here=next((point for point in FERRY if near(s,point)),None)
        if here is None:
            here=min(FERRY,key=lambda point:abs(s['x']-SITES[point][0])+abs(s['y']-SITES[point][1]))
        there=FERRY[1] if here==FERRY[0] else FERRY[0]
        return dict(kind='ferry',point=here,destination=there,near=near(s,here))
    return None

def use(s,p,a):
    option=service(s,p)
    if option is None or a.get('service')!=option['kind']:
        error('Эта услуга здесь недоступна.')
    if not option['near']:
        error('Подойди к отметке на карте.')
    if option['kind']=='market':
        if option['sold']:error('Твоя трава уже куплена.')
        if s['coins']<HERB_PRICE:error('Не хватает монет.')
        s['coins']-=HERB_PRICE
        s['inventory'].append('Лечебная трава')
        p['herb_bought']=True
        s['events'].append(f'У каравана куплена лечебная трава за {HERB_PRICE} монет.')
    else:
        x,y,name=SITES[option['destination']]
        s.update(x=x,y=y,sx=0,sy=0,pace=0)
        s['events'].append('Переправа · '+name)
    p['rev']+=1

def action(s,a):
    # The caller runs this and writes the save in the same server transaction.
    p=state(s);kind=a['kind']
    if type(a.get('rev')) is not int or a['rev']!=p['rev']:
        error('Квартал уже изменился. Посмотри новую подсказку.')
    if kind=='lantern94_use':
        return use(s,p,a)
    if p['outcome']:
        error('Караван уже прошёл. Изменение осталось на карте.')
    if kind=='lantern94_choose':
        route=a.get('route')
        if not near(s,'lantern_board') or p['route'] or not isinstance(route,str) or route not in ROUTES:
            error('Выбери путь рядом с караваном.')
        p.update(route=route,step=0,rev=p['rev']+1)
        s['events'].append(ROUTES[route][0]+'. '+ROUTES[route][1])
        return
    if kind=='lantern94_reset':
        if not p['route'] or not near(s,'lantern_board'):
            error('Чтобы сменить маршрут, вернись к каравану.')
        p.update(route=None,step=0,rev=p['rev']+1)
        s['events'].append('Караван ещё ждёт. Можно выбрать другой путь.')
        return
    route=p['route'];choice=a.get('choice')
    if kind!='lantern94_act' or route not in STEPS or type(choice) is not int or choice not in (0,1):
        error('Сначала выбери путь у каравана.')
    point,_,_,correct=STEPS[route][p['step']]
    if not near(s,point):error('Подойди к следующей отметке.')
    p['rev']+=1
    if choice!=correct:
        s['events'].append(('Телега устояла. Присмотрись к движению налётчика.',
                            'Дозор не ответил. Выбитая на меди подсказка осталась.',
                            'Вода хлынула обратно. Выжди и посмотри на поплавок.')[('street','roof','tunnel').index(route)])
        return
    p['step']+=1
    if p['step']<len(STEPS[route]):
        s['events'].append('Путь расчищен. Иди к следующей отметке.')
        return
    p['outcome']=route
    s['xp']+=18;s['coins']+=12
    s['events'].append(OUTCOMES[route][0]+' · 18 опыта, 12 монет.')

def view(s):
    p=state(s);route=p['route'];outcome=p['outcome'];step=None
    if route and not outcome:
        point,hint,choices,_=STEPS[route][p['step']]
        step=dict(point=point,hint=hint,choices=choices,near=near(s,point),number=p['step']+1,total=len(STEPS[route]))
    return dict(p,board=near(s,'lantern_board'),routes=[dict(key=k,label=l,consequence=h) for k,(l,h) in ROUTES.items()],
                task=step,ending=OUTCOMES.get(outcome),service=service(s,p),title='Квартал Медных фонарей')
