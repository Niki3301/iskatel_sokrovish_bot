"""Invitation-only, server-resolved arena. Call storage functions inside a write transaction."""
import json
from secrets import token_hex, choice

import arena_rank
import season88
import team88
import replay89
import spectate89

from dojo import STYLES

HP, LIMIT, TURN, LOBBY = 36, 18, 30, 90
ACTIONS = ('arena_invite','arena_accept','arena_style','arena_turn','arena_leave','arena_rematch','arena_dismiss','arena_queue','arena_unqueue','arena_watch')
BOARDS = {
    'circle': ('Лунный круг', 'Открытый круг: можно зайти с обоих флангов.', ('.......','.......','.......')),
    'bridge': ('Пепельный мост', 'Один ряд на переправе: уклоняться вбок можно только у краёв.', ('..###..','.......','..###..')),
    'yard': ('Кузнечный двор', 'Каменные укрытия обрывают рывок по прямой. Их можно обойти.', ('.......','..#.#..','.......')),
}
STEPS = {'west':(-1,0,'← Шаг'),'east':(1,0,'Шаг →'),'north':(0,-1,'↑ Шаг'),'south':(0,1,'↓ Шаг')}
BASIC = {'strike':('Удар','Шесть урона рядом после перемещения.'),'brace':('Блок','Вдвое меньше урона.')}
SPECIAL = {
    'predator':{'pounce':('Рывок','По прямой на 2–4 клетки. Набирает натиск при попадании.'),
                'backstep':('Отскок','Два шага от соперника. Набирает натиск.'),
                'rake':('Серия','12 урона рядом. Расходует натиск.')},
    'guard':{'parry':('Перехват','Останавливает одиночную атаку рядом, но не серию.'),
             'bash':('Толчок','Отталкивает соперника на свободную клетку.'),
             'riposte':('Возврат','Ответный удар после перехвата, достаёт с двух клеток.')},
    'echo':{'decoy':('Ложный след','Отводит одиночную атаку и заряжает обман.'),
            'slip':('Скольжение','Боковой шаг к свободной клетке, не вплотную к сопернику.'),
            'ambush':('Выход из эха','Шаг за спину и удар. Расходует обман.')},
}
START = {'circle':[[1,1],[5,1]],'bridge':[[1,1],[5,1]],'yard':[[1,1],[5,1]]}

def fail(text):
    raise ValueError('Арена: '+text)

def sub(a,b):
    return [a[0]-b[0],a[1]-b[1]]

def plus(a,b,n=1):
    return [a[0]+b[0]*n,a[1]+b[1]*n]

def distance(a,b):
    return sum(map(abs,sub(a,b)))

def axis(a,b):
    x,y=sub(a,b)
    return [1 if x>0 else -1,0] if abs(x)>=abs(y) else [0,1 if y>0 else -1]

def free(m,p):
    x,y=p
    return 0<=x<7 and 0<=y<3 and BOARDS[m['map']][2][y][x]=='.'

def clear(m,a,b,cap):
    n=distance(a,b)
    return 1<=n<=cap and (a[0]==b[0] or a[1]==b[1]) and all(free(m,plus(a,axis(b,a),i)) for i in range(1,n))

def move_to(m,i,key):
    p,q=m['pos'][i],m['pos'][1-i]
    d=axis(p,q)
    if key in STEPS:return plus(p,STEPS[key])
    if key=='backstep':
        return plus(p,d,2) if free(m,plus(p,d)) else None
    if key=='slip':
        return next((r for r in (plus(p,[-d[1],d[0]]),plus(p,[d[1],-d[0]]))
                     if free(m,r) and distance(r,q)>1),None)
    if key=='pounce' and distance(p,q)>=2 and clear(m,p,q,4):return plus(q,d)
    if key=='ambush' and m['charge'][i] and clear(m,p,q,3):return plus(q,d,-1)
    return None

def allowed(m,i,key):
    if not isinstance(key,str):return False
    style=m['styles'][i]
    p,q=m['pos'][i],m['pos'][1-i]
    if key in STEPS or key in ('backstep','slip','pounce','ambush') and key in SPECIAL[style]:
        nxt=move_to(m,i,key)
        return bool(nxt is not None and free(m,nxt) and nxt!=q)
    if key=='brace':return True
    if key=='strike':return distance(p,q)==1
    if key not in SPECIAL[style]:return False
    if key=='bash':return distance(p,q)==1
    if key=='rake':return m['charge'][i] and distance(p,q)==1
    if key=='riposte':return m['charge'][i] and clear(m,p,q,2)
    return True

def new(names,board,now):
    return dict(id=token_hex(8),names=names,map=board,rev=0,turn=0,phase='invite',until=now+LOBBY,
                **fresh_round(board))

def fresh_round(board):
    return dict(pos=[p[:] for p in START[board]],hp=[HP,HP],styles=[None,None],charge=[False,False],
                picks=[None,None],again=[False,False],winner=None,reason='',last=None,tape=[])

def advance(m,phase,until):
    m.update(phase=phase,until=until,rev=m['rev']+1)

def finish(m,winner,reason,now):
    advance(m,'ended',now+86400)
    m.update(winner=winner,reason=reason,picks=[None,None],finished_at=now)

def resolve(m,now):
    keys=m['picks'][:]
    old=[p[:] for p in m['pos']]
    before=m['hp'][:]
    proposed=[move_to(m,i,k) or old[i] for i,k in enumerate(keys)]
    if proposed[0]!=proposed[1]:
        m['pos']=proposed
    hits=[0,0]
    blocked=[None,None]
    values={'strike':6,'pounce':5,'rake':12,'riposte':9,'ambush':10,'bash':4}
    for i,k in enumerate(keys):
        j=1-i
        if k=='backstep' and m['pos'][i]!=old[i]:m['charge'][i]=True
        if k in ('rake','riposte','ambush'):m['charge'][i]=False
        if k not in values:continue
        p,q=m['pos'][i],m['pos'][j]
        on_target=clear(m,p,q,2) if k=='riposte' else distance(p,q)==1
        if k in ('pounce','ambush') and p==old[i]:on_target=False
        if not on_target:
            blocked[i]='промах'
        elif keys[j]=='parry' and k!='rake' and distance(p,q)==1 or keys[j]=='decoy' and k!='rake':
            m['charge'][j]=True
            blocked[i]='перехват' if keys[j]=='parry' else 'ложный след'
        else:
            hits[i]=values[k] if keys[j]!='brace' else values[k]//2
            if keys[j]=='brace':blocked[i]='блок'
            if k=='pounce':m['charge'][i]=True
    # Knockbacks are evaluated against the same snapshot, not by player order.
    pushes=[None,None]
    for i,k in enumerate(keys):
        if k=='bash' and hits[i]:
            p,q=m['pos'][i],m['pos'][1-i]
            r=plus(q,axis(q,p))
            if free(m,r):pushes[1-i]=r
    for i,r in enumerate(pushes):
        if r is not None:m['pos'][i]=r
    m['hp']=[max(0,m['hp'][i]-hits[1-i]) for i in range(2)]
    m['last']=dict(actions=keys,damage=hits,counters=blocked)
    m.setdefault('tape',[]).append(dict(turn=m['turn']+1,at=now,before=before,hp=m['hp'][:],
        pos=[p[:] for p in m['pos']],from_pos=old,actions=keys,counters=blocked,hits=hits[::-1]))
    if m.get('ranked'):
        worst=m.setdefault('worst',[None,None])
        attacks=m.setdefault('attacks',[0,0])
        m['total_damage']=m.get('total_damage',0)+sum(hits)
        for i,dealt in enumerate(hits):
            if keys[i] in values and blocked[i]!='промах':attacks[i]+=1
            j=1-i
            if dealt and (not worst[j] or dealt>worst[j][1]):
                worst[j]=[m['turn']+1,dealt,keys[i],blocked[i]=='блок']

    m.update(turn=m['turn']+1,picks=[None,None])
    a,b=m['hp']
    if not min(a,b) or m['turn']>=LIMIT:
        finish(m,None if a==b else int(b>a),'Здоровье' if min(a,b)==0 else 'Лимит ходов',now)
    else:
        advance(m,'battle',now+TURN)

def save(c,m):
    replay89.snapshot(c,m,'solo')
    spectate89.sync(c,m)
    c.execute('UPDATE arena_matches SET details=?,expires=? WHERE id=?',(json.dumps(m),m['until'],m['id']))

def load(c,t,now):
    row=c.execute('SELECT m.details,s.seat FROM arena_seats s JOIN arena_matches m ON m.id=s.match_id WHERE s.actor=?',(t,)).fetchone()
    if not row:return None,None
    m,i=json.loads(row[0]),row[1]
    if m['until']<=now and m['phase'] in ('choose','battle'):
        picked=m['styles'] if m['phase']=='choose' else m['picks']
        win=next((k for k in range(2) if picked[k] and not picked[1-k]),None)
        m['abandoned_both']=not any(picked)
        deadline=m['until']
        finish(m,win,'Время вышло',now)
        arena_rank.record(c,m,deadline)
        save(c,m)
    elif m['until']<=now:
        if m['phase']=='invite':
            finish(m,None,'Приглашение истекло',now)
            save(c,m)
        else:
            c.execute('DELETE FROM arena_seats WHERE match_id=?',(m['id'],))
            c.execute('DELETE FROM arena_matches WHERE id=?',(m['id'],))
            return None,None
    return m,i

def session_view(m,i):
    if not m:return None
    j=1-i
    d={k:m[k] for k in ('id','names','map','rev','turn','phase','until','hp','pos','winner','reason','last')}
    d['watch']=spectate89.menu(m,i)
    d.update(ranked=bool(m.get('ranked')),season=m.get('season'),
             replay=m.get('replay_id',m['id']) if m['phase']=='ended' and m.get('tape') and m.get('replay_actors') else None,seat=i,my_style=m['styles'][i],my_pick=m['picks'][i],my_again=m['again'][i],opponent_again=m['again'][j],
             opponent_ready=bool((m['styles'] if m['phase']=='choose' else m['picks'])[j]),
             charge=m['charge'][i],styles=m['styles'] if m['phase'] in ('battle','ended') else None)
    if m['phase']=='battle' and m['picks'][i] is None:
        moves={k:(v[2],'На соседнюю свободную клетку.') for k,v in STEPS.items()}|BASIC|SPECIAL[m['styles'][i]]
        d['moves']=[dict(key=k,label=label,note=note,allowed=allowed(m,i,k)) for k,(label,note) in moves.items()]
    return d

def register(c,m,actors):
    m['replay_actors']=list(actors)
    m['replay_board']=BOARDS[m['map']][2]
    c.execute('INSERT INTO arena_matches VALUES (?,?,?)',(m['id'],json.dumps(m),m['until']))
    for seat,actor in enumerate(actors):
        c.execute('INSERT INTO arena_seats VALUES (?,?,?)',(actor,m['id'],seat))
    # Bound cleanup. Resolve live timeouts before discarding expired matches.
    for (mid,old) in c.execute('SELECT id,details FROM arena_matches WHERE expires<? ORDER BY expires LIMIT 10',(m['until']-86500,)).fetchall():
        old=json.loads(old)
        if old.get('ranked') and old['phase']!='ended':
            picked=old['styles'] if old['phase']=='choose' else old['picks']
            win=next((k for k in range(2) if picked[k] and not picked[1-k]),None)
            old['abandoned_both']=not any(picked)
            deadline=old['until']
            finish(old,win,'Время вышло',deadline)
            arena_rank.record(c,old,deadline)
        replay89.snapshot(c,old,'solo')
        if 'watch_flags' in old:spectate89.sync(c,old)
        c.execute('DELETE FROM arena_seats WHERE match_id=?',(mid,))
        c.execute('DELETE FROM arena_matches WHERE id=?',(mid,))

def try_queue(c,t,s,presence,now):
    if not arena_rank.ticket(c,t,now):return None
    other=arena_rank.choose(c,t,presence,now)
    if not other:return None
    peer,_=load(c,other,now)
    if peer:
        arena_rank.unqueue(c,other)
        return None
    board=choice(tuple(BOARDS))
    m=new([s['name'],presence[other]['name']],board,now)
    m.update(ranked=True,season=season88.current(now)['id'])
    advance(m,'choose',now+LOBBY)
    register(c,m,(t,other))
    for k in (t,other):arena_rank.unqueue(c,k)
    return m

def view(c,t,presence,now,s=None):
    m,i=load(c,t,now)
    if not m and s:
        m=try_queue(c,t,s,presence,now)
        i=0
    peers=[{k:p[k] for k in ('id','name')} for p in list(presence.values())[:60]]
    return dict(match=session_view(m,i),peers=peers,boards=BOARDS,styles=STYLES,hp=HP,limit=LIMIT,now=now,
                ranking=arena_rank.view(c,t,now))

def action(c,t,s,a,presence,now):
    kind=a['kind']
    m,i=load(c,t,now)
    if kind=='arena_queue':
        if m or team88.busy(c,t,now):fail('Сначала закрой текущий матч или очередь.')
        arena_rank.queue(c,t,now)
        return session_view(try_queue(c,t,s,{k:p for k,p in presence.items() if k!=t},now),0)
    if kind=='arena_unqueue':
        if m:fail('Соперник уже найден.')
        arena_rank.unqueue(c,t)
        return None
    if kind=='arena_invite':
        if m or arena_rank.ticket(c,t,now) or team88.busy(c,t,now):fail('Сначала закрой текущий матч или выйди из очереди.')
        board=a.get('board')
        if not isinstance(board,str) or board not in BOARDS:fail('Выбери арену.')
        pair=next(((k,p) for k,p in presence.items() if k!=t and p['id']==a.get('id')),None)
        if not pair:fail('Игрок уже не в сети.')
        op,other=pair
        peer,_=load(c,op,now)
        if peer or arena_rank.ticket(c,op,now) or team88.busy(c,op,now):fail('Игрок уже участвует в матче или стоит в очереди.')
        m=new([s['name'],other['name']],board,now)
        register(c,m,(t,op))
        return session_view(m,0)
    if not m or a.get('match')!=m['id'] or type(a.get('rev'))!=int or a['rev']!=m['rev']:
        fail('Матч уже изменился.')
    phase=m['phase']
    if kind=='arena_watch':
        spectate89.consent(m,i,a.get('allow'))
    elif kind=='arena_accept' and phase=='invite' and i==1:
        advance(m,'choose',now+LOBBY)
    elif kind=='arena_style' and phase=='choose':
        style=a.get('style')
        if not isinstance(style,str) or style not in STYLES or m['styles'][i]:fail('Стиль уже выбран или недоступен.')
        m['styles'][i]=style
        if all(m['styles']):advance(m,'battle',now+TURN)
    elif kind=='arena_turn' and phase=='battle':
        key=a.get('move')
        if m['picks'][i] is not None or not allowed(m,i,key):fail('Ход уже принят или недоступен.')
        m['picks'][i]=key
        if all(m['picks']):resolve(m,now)
    elif kind=='arena_leave' and phase!='ended':
        finish(m,1-i if phase=='battle' else None,'Сдача' if phase=='battle' else 'Приглашение или выбор отменены',now)
    elif kind=='arena_rematch' and phase=='ended' and m['turn']>0 and not m.get('ranked'):
        if c.execute('SELECT COUNT(*) FROM arena_seats WHERE match_id=?',(m['id'],)).fetchone()[0]!=2:
            fail('Другой игрок покинул матч.')
        m['again'][i]=True
        if all(m['again']):
            m.update(turn=0,replay_id=token_hex(8),watch_flags=[False,False],**fresh_round(m['map']))
            m.pop('watch_code',None)
            advance(m,'choose',now+LOBBY)
    elif kind=='arena_dismiss' and phase=='ended':
        c.execute('DELETE FROM arena_seats WHERE actor=?',(t,))
        if not c.execute('SELECT 1 FROM arena_seats WHERE match_id=?',(m['id'],)).fetchone():
            c.execute('DELETE FROM arena_matches WHERE id=?',(m['id'],))
        return None
    else:
        fail('Действие недоступно.')
    arena_rank.record(c,m,now)
    save(c,m)
    return session_view(m,i)
