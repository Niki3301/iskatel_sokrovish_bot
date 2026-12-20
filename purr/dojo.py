"""Fair, isolated training matches. The UI never supplies positions, stats or outcomes."""
from secrets import token_hex
from dojo_specs import KITS, SLAM, RETURN

CELLS=7
PLAYER_HP=36
RIVAL_HP=30
LIMIT=18
ACTIONS=('dojo_start','dojo_turn','dojo_exit')
STYLES={
    'predator':dict(name='Хищник',icon='爪',hint='Сокращай дистанцию рывком, выходи из дуги и возвращайся серией.'),
    'guard':dict(name='Страж',icon='◆',hint='Парируй одиночный выпад. Ответный удар требует пойманного натиска.'),
    'echo':dict(name='Эхо',icon='◈',hint='Оставь ложную цель под выпадом, уйди из дуги и вернись из эха.'),
}
BASIC=(('left','← Шаг','Одна клетка влево'),('right','Шаг →','Одна клетка вправо'),
       ('strike','Удар','Рядом с наставником'),('brace','Блок','Вдвое меньше урона в этот ход'))
SPECIAL={
    'predator': (('pounce','Рывок','Прыгни к наставнику и набери натиск'),
                 ('backstep','Отскок','Уйди на две клетки от наставника и набери натиск'),
                 ('rake','Серия','Потрать натиск на два быстрых удара рядом')),
    'guard': (('parry','Перехват','Останови отмеченный выпад, но не круговой взмах'),
              ('bash','Толчок','Оттолкни наставника и отступи, если есть место'),
              ('riposte','Возврат','После перехвата шагни к наставнику и ответь')),
    'echo': (('decoy','Ложный след','Оставь двойника под выпадом, чтобы открыть ответ'),
             ('slip','Скольжение','Перейди на ближайшую безопасную клетку за пределами дуги'),
             ('ambush','Выход из эха','Потрать обман, перенесись за наставника и ударь')),
}
CHARGE={'predator':'Натиск','guard':'Пойманный выпад','echo':'Обман'}


def kit_move_list(r):
    kit=KITS.get(r.get('kit'))
    if not kit:
        return ()
    if r.get('prepared')=='hammer':
        return (SLAM,)
    if r.get('shadow') is not None and kit['base']=='echo':
        return (kit['move'],RETURN)
    return (kit['move'],)


def move_list(r):
    if r.get('prepared') in ('hammer','recover'):
        return BASIC+kit_move_list(r)
    return BASIC+SPECIAL[r['style']]+kit_move_list(r)


def start(style, kit=None):
    return dict(id=token_hex(8),style=style,rev=0,player=1,rival=4,hp=PLAYER_HP,enemy_hp=RIVAL_HP,
                charge=False,result='',history=[],fx=None,**({'kit':kit} if kit else {}))


def inside(p,r=None):
    lo,hi=r.get('bounds',(0,CELLS-1)) if r else (0,CELLS-1)
    return lo<=p<=hi


def sign(n):
    return 1 if n>0 else -1


def forecast(r):
    cycle=r.get('pattern',('lunge','sweep','open','lunge','open','sweep'))
    pattern=cycle[r['rev']%len(cycle)]
    p,e=r['player'],r['rival']
    if pattern=='lunge':
        return dict(kind=pattern,tiles=[p],label='Выпад в твою клетку',
                    hint='Сойди с отмеченной клетки или останови выпад перехватом.')
    if pattern=='sweep':
        return dict(kind=pattern,tiles=[i for i in range(CELLS) if inside(i,r) and 0<abs(i-e)<=2],
                    label='Широкая дуга',hint='Выйди из дуги или блокируй. Перехват здесь не сработает.')
    return dict(kind=pattern,tiles=[],label='Наставник открыт',hint='Окно для сближения или атаки.')


def positions(r):
    p,e=r['player'],r['rival']
    away=sign(p-e)
    return p+away,p+away*2,e+away,e-away


def slip_point(r,f):
    p,e=r['player'],r['rival']
    candidates=[q for q in range(CELLS) if inside(q,r) and q!=p and q!=e and q not in f['tiles'] and abs(p-q)<=3]
    return min(candidates,key=lambda q:(abs(q-p),-abs(q-e),q),default=None)


def allowed(r,key,f=None):
    if r['result']:
        return False
    f=f or forecast(r)
    p,e=r['player'],r['rival']
    near=abs(p-e)==1
    short,far,front,behind=positions(r)
    if key in ('left','right'):
        new=p+(-1 if key=='left' else 1)
        return inside(new,r) and new!=e
    if key=='strike':
        return near and not r.get('prepared')
    if key=='brace':
        return True
    if key not in {a[0] for a in move_list(r)} or r.get('prepared')=='recover':
        return False
    if key in {a[0] for a in kit_move_list(r)}:
        return {
            'flurry': near and f['kind']=='open',
            'cross': 2<=abs(p-e)<=3 and inside(behind,r),
            'windup': abs(p-e)<=2,
            'slam': abs(p-e)<=2,
            'catch': f['kind']=='lunge',
            'hook': 2<=abs(p-e)<=3 and f['kind']=='open',
            'shade': f['kind']=='lunge' and slip_point(r,f) is not None,
            'return_shade': r.get('shadow') is not None and r.get('shadow')!=e,
        }[key]
    if key not in {a[0] for a in SPECIAL[r['style']]}:
        return False
    return dict(pounce=2<=abs(p-e)<=4,backstep=inside(far,r),rake=near and r['charge'],
                parry=f['kind']=='lunge',bash=near and inside(behind,r),
                riposte=r['charge'] and abs(p-e)<=2,decoy=f['kind']=='lunge' and inside(short,r),
                slip=f['kind']=='sweep' and p in f['tiles'] and slip_point(r,f) is not None,
                ambush=r['charge'] and inside(behind,r) and abs(p-e)<=4)[key]


def turn(r,key):
    f=forecast(r)
    if not isinstance(key,str) or not allowed(r,key,f):
        raise ValueError('Тренировка: этот приём сейчас недоступен.')
    p,e=r['player'],r['rival']
    short,far,front,behind=positions(r)
    effect=key
    log=next(label for name,label,_ in move_list(r) if name==key)
    r.pop('prepared',None)
    shadow=r.pop('shadow',None)
    harm=damage=0
    if key=='left':r['player']-=1
    elif key=='right':r['player']+=1
    elif key=='strike':damage=6
    elif key=='pounce':r['player']=front;r['charge']=True;damage=4
    elif key=='backstep':r['player']=far;r['charge']=True
    elif key=='rake':r['charge']=False;damage=12
    elif key=='parry':r['charge']=True
    elif key=='bash':
        r['rival']=behind
        r['player']=far if inside(far,r) else short if inside(short,r) else p
        damage=4
    elif key=='riposte':r['player']=front;r['charge']=False;damage=10
    elif key=='decoy':
        r['player']=short;r['charge']=True
    elif key=='slip':r['player']=slip_point(r,f)
    elif key=='ambush':r['player']=behind;r['charge']=False;damage=10
    elif key=='flurry': damage=11;r['prepared']='recover'
    elif key=='cross': r['player']=behind;damage=5
    elif key=='windup': r['prepared']='hammer'
    elif key=='slam':
        damage=0 if p in f['tiles'] and (f['kind']=='sweep' or abs(p-e)>1) else 15
    elif key=='catch':
        if inside(behind,r):r['rival']=behind
    elif key=='hook': r['rival']=p-sign(p-e)
    elif key=='shade': r['player']=slip_point(r,f);r['shadow']=p
    elif key=='return_shade': r['player']=shadow
    r['enemy_hp']=max(0,r['enemy_hp']-damage)
    if r['enemy_hp'] and key not in ('parry','decoy','catch','shade') and not (key=='slam' and damage and f['kind']=='lunge') and r['player'] in f['tiles']:
        harm=(8 if f['kind']=='lunge' else 10)//(2 if key=='brace' else 1)
        r['hp']=max(0,r['hp']-harm)
    if r['enemy_hp'] and key not in ('parry','catch') and f['kind']=='lunge':
        # The rival lands next to the original target; it never shares a cell.
        candidates=[q for q in (p+1,p-1) if inside(q,r) and q!=r['player']]
        if candidates:r['rival']=min(candidates,key=lambda q:abs(q-e))
    r['rev']+=1
    if r['enemy_hp']==0:r['result']='win'
    elif r['hp']==0 or r['rev']>=r.get('max_turns',LIMIT):r['result']='loss'
    r['fx']=dict(key=effect,from_cell=p,damage=damage,harm=harm)
    result=(' · нанесено '+str(damage) if damage else '')+(' · получено '+str(harm) if harm else '')
    if key=='parry':result+=' · выпад остановлен'
    elif key=='decoy':result+=' · наставник ударил двойника'
    elif key=='slip':result+=' · дуга осталась позади'
    elif key=='flurry':result+=' · после серии ход восстановления'
    elif key=='windup':result+=' · молот поднят, шаг отменит замах'
    elif key=='slam' and not damage:result+=' · замах сбит'
    elif key=='catch':result+=' · выпад остановлен'
    elif key=='hook':result+=' · цель подтянута'
    elif key=='shade':result+=' · двойник исчезнет после следующего хода'
    r['history']=(r['history']+[log+result])[-5:]


def apply(s,a):
    k=a['kind']
    r=s.get('dojo_run')
    if k=='dojo_start':
        choice=a.get('style')
        kit=choice if isinstance(choice,str) and choice in KITS else None
        style=KITS[kit]['base'] if kit else choice
        if not isinstance(style,str) or style not in STYLES or (r and not r['result']):
            raise ValueError('Тренировка: закончи текущий поединок или выйди из него.')
        s['dojo_run']=start(style,kit)
        return
    if not r or a.get('run')!=r['id'] or type(a.get('rev'))!=int or a['rev']!=r['rev']:
        raise ValueError('Тренировка: ход уже изменился.')
    if k=='dojo_exit':s.pop('dojo_run');return
    if k=='dojo_turn':turn(r,a.get('action'));return
    raise ValueError()


def match_view(r):
    if not r:return None
    f=forecast(r)
    return dict(r,cells=CELLS,max_hp=PLAYER_HP,max_enemy_hp=r.get('max_enemy_hp',RIVAL_HP),
                max_turns=r.get('max_turns',LIMIT),forecast=f,charge_name=CHARGE[r['style']],
                moves=[dict(key=k,label=label,note=note,allowed=allowed(r,k,f))
                       for k,label,note in move_list(r)])


def view(s):
    return dict(styles=STYLES,kits=KITS,run=match_view(s.get('dojo_run')))
