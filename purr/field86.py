"""Two personal field encounters; gear here never enters arena calculations."""
from secrets import randbelow, token_hex

ACTIONS=('field86_start','field86_step','field86_leave')
KIT={
    'hunter':('Охотник','Свежий запах подсказывает второй перехват; на Шпиле нужно закрыть оба упора.'),
    'scout':('Разведчик','Короткие пути перехвата; промах сбрасывает погоню. После удара проверь смотровую площадку.'),
    'caravan':('Караванщик','Щит держит каменный обвал на месте; тяжёлый груз добавляет третий перехват.'),
}
BOSSES={
    'runner':('Сажевый беглец',(30,20,'Сигнальный стол в Депо'),'Запри пути беглеца. Обычным ударом его не остановить.'),
    'stone':('Гранитный дозорный',(48,4,'Ступени Светового шпиля'),'Выведи его голову под упор, обойди обвал и ударь в открытое ядро.'),
}
FORKS=(
    ((31,19,'Пепел у развилки'),(33,18,'Северная стрелка'),(30,22,'Западный тупик')),
    ((38,21,'Дрожащий настил'),(39,18,'Высокий перрон'),(38,25,'Нижний обход')),
    ((31,24,'Разлитая смола'),(30,18,'Запасная стрелка'),(39,24,'Грузовые ворота')),
)
SHORTCUTS=((32,18,'Рычаг короткой северной стрелки'),(31,21,'Рычаг короткого западного тупика'),
           (38,19,'Рычаг высокого перрона'),(37,25,'Рычаг нижнего обхода'))
LURE=(46,1,'Каменный круг')
SHUTTERS=((43,2,'Западный упор'),(50,2,'Речной упор'))
SHELTER=(47,4,'Арка от обвала')
CORE=(46,0,'Открытое ядро')
LOOKOUT=(49,-3,'Смотровая площадка')
REWARD={'runner':(24,18),'stone':(30,22)}

def near(s,p):
    return (s['region']=='cradle' and s['hp']>0 and not s.get('moon')
            and not s.get('echo') and not s.get('rain76',{}).get('run')
            and not s['hunts']['run'] and not s['bell']['battle']
            and s['embers']['lane'] is None
            and abs(s['x']-p[0])+abs(s['y']-p[1])<=1)

def fail(reason):
    raise ValueError('Вылазка: '+reason)

def marks(r):
    return 3 if r['kit']=='caravan' else 2

def options(r):
    """Options expose public landmarks, not a client-writable position."""
    if r['phase']=='done':return []
    if r['boss']=='runner':
        scout=r['kit']=='scout'
        step=r['n']
        p,left,right=FORKS[step]
        if scout:left,right=SHORTCUTS[step*2:step*2+2]
        if r['phase']=='watch':return [('watch',p,'Прочитать след')]
        if r['phase']=='cut':
            return [('left',left,'Перекрыть левый путь'),('right',right,'Перекрыть правый путь')]
        return [('tag',FORKS[step][0],'Поймать беглеца отмеченной сетью')]
    phase=r['phase']
    if phase=='lure':return [('lure',LURE,'Выманить дозорного')]
    if phase=='shutter':
        return [('west',SHUTTERS[0],'Сбросить западный упор'),('east',SHUTTERS[1],'Сбросить речной упор')]
    if phase=='shock':
        return [('cover',CORE,'Удержать обвал щитом')] if r['kit']=='caravan' else [('cover',SHELTER,'Укрыться от обвала')]
    if phase=='core':return [('core',CORE,'Разбить открытое ядро')]
    return [('report',LOOKOUT,'Проверить, не движется ли камень')]

def status(r):
    phase=r['phase']
    if phase=='done':return 'Победа. Первая награда выдаётся один раз.'
    if r['boss']=='runner':
        if phase=='cut':
            side=('слева','справа')[r['lane']^(r['n']%2)]
            return f'Свежий след {side}. Перекрой этот путь. Перехватов: {r["n"]}/{marks(r)}.'
        if phase=='net':return 'Беглец отрезан: вернись за сетью и поймай его.'
        return f'Беглец сменил путь. Прочитай след у новой развилки. Перехватов: {r["n"]}/{marks(r)}.'
    if phase=='shutter':
        side=('западный','речной')[r['lane']^(r['n']%2)]
        return f'Голова застыла под упором. Сбрось {side} упор.'
    return {
        'lure':'Не бей камень: стань в круг и вызови дозорного.',
        'shock':'Падает камень. Сначала пережди обвал; ядро ещё закрыто.',
        'core':'Дозорный открыт. Теперь можно разбить ядро.',
        'report':'Проверь с вершины, что каменные осколки не движутся.',
    }[phase]

def view(s):
    v=s.get('field86',{})
    r=v.get('run')
    entries=[dict(key=k,title=name,point=point,detail=detail,near=near(s,point),won=k in v.get('won',[]))
             for k,(name,point,detail) in BOSSES.items()]
    return dict(entries=entries,kits=KIT,run=dict(id=r['id'],rev=r['rev'],boss=r['boss'],
                title=BOSSES[r['boss']][0],kit=KIT[r['kit']][0],phase=r['phase'],
                hint=status(r),notice=r['notice'],options=[
                    dict(key=k,point=p,label=label,near=near(s,p)) for k,p,label in options(r)]) if r else None)

def action(s,a):
    d=s.setdefault('field86',{'won':[]})
    k=a['kind']
    r=d.get('run')
    if k=='field86_start':
        boss,kit=a.get('boss'),a.get('kit')
        if not isinstance(boss,str) or boss not in BOSSES or not isinstance(kit,str) or kit not in KIT or r:
            fail('Выбери вылазку и один комплект. Сначала закрой текущую.')
        if not near(s,BOSSES[boss][1]):fail('Сначала подойди к начальной отметке.')
        d['run']=dict(id=token_hex(8),rev=0,boss=boss,kit=kit,lane=randbelow(2),n=0,
                      phase='watch' if boss=='runner' else 'lure',notice='')
        return
    if not r or a.get('ticket')!=r['id'] or type(a.get('rev'))!=int or a['rev']!=r['rev']:
        fail('Эта точка уже изменилась.')
    if k=='field86_leave':
        d.pop('run')
        return
    step=next(((key,p) for key,p,_ in options(r) if key==a.get('step')),None)
    if not step or not near(s,step[1]):
        fail('Это действие не доступно с твоей позиции.')
    key=step[0]
    r['rev']+=1
    r['notice']=''
    lane=r['lane']^(r['n']%2)
    if r['boss']=='runner':
        if key=='watch':r['phase']='cut'
        elif key=='tag':finish(s,d,r)
        elif key!=('left','right')[lane]:
            if r['kit']=='scout':r['n']=0
            r['notice']='Путь оказался пустым. '+('Разведчик потерял все метки.' if r['kit']=='scout' else 'Пройденные засечки сохранены.')
            r['phase']='watch'
        else:
            if r['n']+1==marks(r):r['phase']='net'
            else:
                r['n']+=1
                r['phase']='cut' if r['kit']=='hunter' else 'watch'
    elif key=='lure':r['phase']='shutter'
    elif key in ('west','east'):
        if key!=('west','east')[lane]:
            r['phase']='lure';r['notice']='Камень не попал в упор. Вымани дозорного снова.'
        elif r['kit']=='hunter' and r['n']==0:
            r['n']=1;r['phase']='lure';r['notice']='Первый упор сработал. Нужен второй.'
        else:r['phase']='shock'
    elif key=='cover':r['phase']='core'
    elif key=='core' and r['kit']=='scout':r['phase']='report'
    else:finish(s,d,r)

def finish(s,d,r):
    r['phase']='done'
    key=r['boss']
    if key in d['won']:
        r['notice']='Тренировочный повтор, без повторной награды.'
        return
    d['won'].append(key)
    xp,coins=REWARD[key]
    s['xp']+=xp
    s['coins']+=coins
    r['notice']=f'{BOSSES[key][0]} повержен: {xp} опыта, {coins} монет.'
    s['events'].append(r['notice'])
