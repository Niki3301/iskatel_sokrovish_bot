"""Cooperative operation with transactional checkpoints and private role actions."""
import json
from secrets import token_hex

import fellowship
import raincity

START=(24,22,'Старая кузница')
OP=('exp_start','exp_role','exp_signal','exp_valve','exp_guard','exp_leave','exp_claim')
ROLES={'scout':'Разведчик','mechanic':'Механик','guard':'Страж'}
MODE={'team':'Группа','hard':'Штормовой маршрут','solo':'Одиночный маршрут'}
PLANS={
    'team':(
        ('scout','signal',(15,13,'Крыши дозора · прочитать сигналы')),
        ('mechanic','valve',(19,18,'Рынок · выставить задвижку')),
        ('guard','fight',(24,22,'Кузница · остановить насос')),
    ),
    'hard':(
        ('scout','signal',(24,14,'Дозорная башня · прочитать штормовой сигнал')),
        ('guard','valve',(13,20,'Служебный шлюз · перекрыть затопленный обход')),
        ('mechanic','valve',(24,22,'Кузница · переключить обратную тягу')),
        ('guard','fight',(19,18,'Затопленный рынок · остановить насос')),
    ),
    'solo':(
        ('scout','signal',(20,21,'Тайник · найти поплавок с отметками')),
        ('mechanic','valve',(13,20,'Шлюз · настроить ручной клапан')),
        ('guard','fight',(24,22,'Кузница · остановить насос вручную')),
    ),
}
TICKS={
    'team':(('left','block'),('right','dodge'),('left','block')),
    'hard':(('right','dodge'),('left','block'),('left','dodge')),
    'solo':(('right','block'),('left','dodge')),
}
SIDES={'left':'Левый','right':'Правый'}
DEFENSE={'block':'Блок','dodge':'Уворот'}
TTL=172800
LOBBY=600

def fail(message):
    raise ValueError('Вылазка: '+message)

def near(s,point):
    return (s['region']=='cradle' and s['hp']>0 and raincity.close(s,point)
            and not s.get('echo') and not s.get('moon') and not s['hunts']['run']
            and not s.get('rain76',{}).get('run') and not s['bell']['battle'] and s['embers']['lane'] is None)

def get(c,t,now):
    row=c.execute('SELECT r.details,m.seat FROM rain_expeditions r JOIN rain_expedition_members m '
                  'ON r.id=m.run_id WHERE m.actor=?',(t,)).fetchone()
    if not row:return None,None
    d,i=json.loads(row[0]),row[1]
    if now>=d['expires']:
        drop(c,d['id'])
        return None,None
    return d,i

def drop(c,run):
    c.execute('DELETE FROM rain_expedition_members WHERE run_id=?',(run,))
    c.execute('DELETE FROM rain_expeditions WHERE id=?',(run,))

def store(c,d,now):
    d['expires']=now+(LOBBY if d['phase']=='lobby' else TTL)
    c.execute('UPDATE rain_expeditions SET details=?,expires=? WHERE id=?',(json.dumps(d),d['expires'],d['id']))

def seat(d,role):
    if role in d['roles']:return d['roles'].index(role)
    # With two participants, the guard inherits an unfilled station; if no
    # one chose Guard, the Scout covers it. In solo both hands belong to one.
    if 'guard' in d['roles']:return d['roles'].index('guard')
    if 'scout' in d['roles']:return d['roles'].index('scout')
    return 0

def new(mode,names,now):
    solo=mode=='solo'
    return dict(id=token_hex(8),mode=mode,names=names,rev=0,stage=0,round=0,phase='route' if solo else 'lobby',
                roles=['scout'] if solo else [None]*len(names),expires=now+(TTL if solo else LOBBY),
                signal=None,choices={},pressure=0,claimed=[False]*len(names),notice='')

def register(c,d,actors,now):
    # Expired reservations never pin a future group.
    for (rid,) in c.execute('SELECT id FROM rain_expeditions WHERE expires<=? ORDER BY expires LIMIT 16',(now,)).fetchall():
        drop(c,rid)
    c.execute('INSERT INTO rain_expeditions VALUES (?,?,?)',(d['id'],json.dumps(d),d['expires']))
    for i,k in enumerate(actors):c.execute('INSERT INTO rain_expedition_members VALUES (?,?,?)',(k,d['id'],i))

def plan(d):
    return PLANS[d['mode']]

def shift(d):
    d['stage']+=1;d['rev']+=1

def signal(d):
    return 'right' if d['mode']=='hard' else 'left' if d['mode']=='team' else 'right'

def invert(side):
    return 'left' if side=='right' else 'right'

def valve(d):
    # The second hard-mode station reverses the mark, so repeating the
    # first valve setting cannot complete that route.
    return invert(signal(d)) if d['mode']=='hard' and d['stage']==2 else signal(d)

def fighter(d):
    return TICKS[d['mode']][d['round']]

def feedback(d,correct):
    if correct:
        d['round']+=1;d['pressure']=max(0,d['pressure']-1)
        if d['round']==len(TICKS[d['mode']]):
            d['phase']='done';d['notice']='Насос остановлен, припасы найдены.'
        else:d['notice']='Волна погашена. Контрольная точка записана.'
    else:
        d['pressure']+=1
        d['notice']='Волна сорвала действие. Повтори с контрольной точки.'
        if d['pressure']==3:
            d['pressure']=0
            d['notice']='Аварийный сброс. Пройденные волны сохранены.'
    d['rev']+=1;d['choices']={}

def public(c,d,i,online,t,s):
    if not d:return None
    joined={seat:actor for actor,seat in c.execute('SELECT actor,seat FROM rain_expedition_members WHERE run_id=?',(d['id'],))}
    members=[dict(name=name,role=d['roles'][j],online=joined.get(j)==t or joined.get(j) in online,claimed=d['claimed'][j])
             for j,name in enumerate(d['names'])]
    phase=d['phase']
    result={k:d[k] for k in ('id','mode','rev','stage','round','phase','pressure','notice')}
    result.update(members=members,you=i,total=len(plan(d)),rounds=len(TICKS[d['mode']]),
                  mine_claimed=d['claimed'][i],leader=i==0,at_start=near(s,START))
    if phase=='lobby':
        result['available']=[k for k in ROLES if k not in d['roles']]
    if phase=='route':
        role,kind,point=plan(d)[d['stage']]
        allowed=[]
        wave=None
        if kind=='fight':
            line,warning=fighter(d)
            if 'scout' not in d['choices']:
                if i==seat(d,'scout'):allowed.append('signal')
            else:
                wave=dict(side=SIDES[line],defense=DEFENSE[warning],reverse=d['mode']=='hard' and d['round']%2==1)
                if i==seat(d,'mechanic') and 'mechanic' not in d['choices']:allowed.append('valve')
                if i==seat(d,'guard') and 'guard' not in d['choices']:allowed.append('guard')
        elif i==seat(d,role):
            allowed.append(kind)
        stage_hint=''
        if kind=='valve' and d['signal']:stage_hint='Метка: '+SIDES[d['signal']]+'.'+(
            ' Обратная тяга: поверни противоположный клапан.' if d['mode']=='hard' and d['stage']==2 else '')
        result.update(point=point,kind=kind,near=near(s,point),role=role,doer=seat(d,role),allowed=allowed,
                      called=wave,stage_hint=stage_hint,ready=list(d['choices']))
    return result

def view(c,t,s,online,now):
    d,i=get(c,t,now)
    group=fellowship.group(c,t)
    actors=group[4] if group else []
    return dict(start=START,near=near(s,START),size=len(actors),leader=bool(actors and actors[0]==t),
                roles=ROLES,modes=MODE,run=public(c,d,i,online,t,s))

def action(c,t,s,a,online,now):
    d,i=get(c,t,now);k=a['kind']
    if k=='exp_start':
        mode=a.get('mode')
        if not isinstance(mode,str) or mode not in MODE or d or not near(s,START):
            fail('Начало у старой кузницы. Сначала закрой прежнюю вылазку.')
        actors=[t];names=[s['name']]
        if mode!='solo':
            g=fellowship.group(c,t)
            if not g or g[4][0]!=t or len(g[4]) not in (2,3):fail('Нужна группа из 2–3 игроков. Начинает лидер.')
            actors=g[4]
            for other in actors[1:]:
                row=c.execute('SELECT state FROM players WHERE token=?',(other,)).fetchone()
                if not row or other not in online or online[other]['region']!='cradle' or get(c,other,now)[0]:
                    fail('Все участники должны быть в сети, в Колыбели и без другой вылазки.')
                names.append(json.loads(row[0])['name'])
        d=new(mode,names,now)
        register(c,d,actors,now)
        return
    if not d or a.get('run')!=d['id'] or type(a.get('rev'))!=int or a['rev']!=d['rev']:
        fail('Контрольная точка изменилась.')
    if k=='exp_leave':
        if d['phase']=='done':
            c.execute('DELETE FROM rain_expedition_members WHERE actor=?',(t,))
            if not c.execute('SELECT 1 FROM rain_expedition_members WHERE run_id=?',(d['id'],)).fetchone():drop(c,d['id'])
        else:drop(c,d['id'])
        return
    if k=='exp_role' and d['phase']=='lobby':
        role=a.get('role')
        if not isinstance(role,str) or role not in ROLES or not near(s,START) or d['roles'][i] or role in d['roles']:
            fail('Подойди к кузнице и выбери свободную роль.')
        d['roles'][i]=role
        if all(d['roles']):
            d['phase']='route';d['rev']+=1
    elif k=='exp_claim' and d['phase']=='done':
        if d['claimed'][i]:fail('Награда уже получена.')
        d['claimed'][i]=True
        claimed=s.setdefault('rain_exp77_awards',[])
        if d['mode'] in claimed:
            d['notice']='Первую награду этого маршрута ты уже получил.'
        else:
            claimed.append(d['mode'])
            xp,coins={'team':(24,18),'hard':(32,23),'solo':(16,12)}[d['mode']]
            s['xp']+=xp;s['coins']+=coins
            s['inventory'].append('Зелье восстановления')
            s['events'].append(f'Насосная · {xp} опыта, {coins} монет и зелье.')
    elif d['phase']=='route':
        role,kind,point=plan(d)[d['stage']]
        if not near(s,point):fail('Сначала подойди к отметке маршрута.')
        if kind=='signal' and k=='exp_signal' and i==seat(d,role):
            d['signal']=signal(d);d['notice']='Сигнал прочитан. Настройка отмечена в журнале вылазки.';shift(d)
        elif kind=='valve' and k=='exp_valve' and i==seat(d,role) and isinstance(a.get('value'),str) and a['value'] in SIDES:
            if a['value']==valve(d):
                d['notice']='Клапан выставлен. Контрольная точка записана.';shift(d)
            else:
                d['notice']='Клапан не совпал с отметкой. Сверь сигнал.'
        elif kind=='fight':
            key={'exp_signal':'scout','exp_valve':'mechanic','exp_guard':'guard'}.get(k)
            if not key or i!=seat(d,key) or key in d['choices'] or key!='scout' and 'scout' not in d['choices']:
                fail('Этот ход принадлежит другой роли или уже принят.')
            val=a.get('value')
            if (key=='mechanic' and (not isinstance(val,str) or val not in SIDES)
                or key=='guard' and (not isinstance(val,str) or val not in DEFENSE)):
                fail('Выбери действие станции.')
            d['choices'][key]=True if key=='scout' else val
            if len(d['choices'])==3:
                side,defense=fighter(d)
                if d['mode']=='hard' and d['round']%2==1:side=invert(side)
                feedback(d,d['choices']['mechanic']==side and d['choices']['guard']==defense)
        else:fail('Сейчас очередь другой роли.')
    else:fail('Действие недоступно.')
    store(c,d,now)
