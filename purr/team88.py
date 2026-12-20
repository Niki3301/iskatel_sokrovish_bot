"""Transactional, unrated 2×2. All picks remain private until the round ends."""
import json
import replay89
from secrets import token_hex

TTL=180
DRAFT=50
TURN=35
RESULT=600
LIMIT=12
HP=28
ROLES={'striker':'Нападающий','guard':'Страж'}
OP=tuple('team88_'+k for k in ('queue','unqueue','role','turn','leave','dismiss'))

def fail(reason):
    raise ValueError('Арена: '+reason)

def ticket(c,t,now):
    row=c.execute('SELECT expires FROM team88_queue WHERE actor=?',(t,)).fetchone()
    return row[0] if row and row[0]>now else None

def busy(c,t,now):
    return bool(ticket(c,t,now) or load(c,t,now)[0])

def solo_busy(c,t,now):
    return bool(c.execute('SELECT 1 FROM arena_queue WHERE actor=? AND expires>?',(t,now)).fetchone()
                or c.execute('SELECT 1 FROM arena_seats WHERE actor=?',(t,)).fetchone())

def new(names,now):
    return dict(id=token_hex(8),names=names,rev=0,turn=0,phase='choose',until=now+DRAFT,
                roles=[None]*4,picks=[None]*4,hp=[HP]*4,lane=[0,1,0,1],left=[False]*4,
                misses=[0]*4,win=None,reason='',last=None,tape=[])

def save(c,r):
    replay89.snapshot(c,r,'team')
    c.execute('UPDATE team88_matches SET details=?,expires=? WHERE id=?',(json.dumps(r),r['until'],r['id']))

def drop(c,match):
    c.execute('DELETE FROM team88_seats WHERE match_id=?',(match,))
    c.execute('DELETE FROM team88_matches WHERE id=?',(match,))

def finish(r,now,winner,reason):
    r.update(phase='ended',until=now+RESULT,win=winner,reason=reason,finished_at=now)
    r['rev']+=1

def alive(r,i):
    return r['hp'][i]>0 and not r['left'][i]

def winner(r):
    a=sum(r['hp'][:2]);b=sum(r['hp'][2:])
    return None if a==b else int(b>a)

def resolve(r,now):
    selected=r['picks']
    if not any(selected):
        finish(r,now,None,'Все пропустили ход')
        return
    fought=[alive(r,i) for i in range(4)]
    before=r['hp'][:];from_lane=r['lane'][:]
    for i,yes in enumerate(fought):
        if not yes:continue
        r['misses'][i]=0 if selected[i] else r['misses'][i]+1
    for i in (0,2):
        if fought[i] and fought[i+1] and any(selected[j] and selected[j][0]=='swap' for j in (i,i+1)):
            r['lane'][i],r['lane'][i+1]=r['lane'][i+1],r['lane'][i]
    shield=[0]*4;damage=[0]*4
    for i,move in enumerate(selected):
        if not move or not fought[i]:continue
        key,target=move
        if key=='brace':shield[i]+=6 if r['roles'][i]=='guard' else 4
        if key=='cover':shield[i^1]+=7 if r['roles'][i]=='guard' else 5
        if key=='strike' and fought[target]:
            damage[target]+=(9 if r['roles'][i]=='striker' else 7) if r['lane'][i]==r['lane'][target] else 4
    blocked=[min(d,h) for d,h in zip(damage,shield)]
    hits=[d-b for d,b in zip(damage,blocked)]
    for i in range(4):
        r['hp'][i]=max(0,r['hp'][i]-hits[i])
        if r['misses'][i]>=2:
            r['left'][i]=True
            r['hp'][i]=0
    r['turn']+=1
    r['picks']=[None]*4
    r['last']=dict(turn=r['turn'],hits=hits,blocked=blocked)
    r.setdefault('tape',[]).append(dict(r['last'],before=before,hp=r['hp'][:],
        actions=selected,lane=r['lane'][:],from_lane=from_lane))
    if not sum(r['hp'][:2]) or not sum(r['hp'][2:]) or r['turn']>=LIMIT:
        finish(r,now,winner(r),'Лимит раундов' if r['turn']>=LIMIT else 'Команда выбыла')
    else:
        r['rev']+=1
        r['until']=now+TURN

def load(c,t,now):
    row=c.execute('''SELECT m.details,s.seat FROM team88_seats s
                     JOIN team88_matches m ON m.id=s.match_id WHERE s.actor=?''',(t,)).fetchone()
    if not row:return None,None
    r,i=json.loads(row[0]),row[1]
    if now>=r['until']:
        if r['phase']=='ended':
            drop(c,r['id']);return None,None
        if r['phase']=='choose':finish(r,now,None,'Не все выбрали роль')
        # After a long gap with no players, close the match rather than extend it endlessly.
        elif now>=r['until']+TURN:finish(r,now,None,'Истекло время на возвращение')
        else:resolve(r,now)
        save(c,r)
    return r,i

def public(r,i,online):
    if not r:return None
    status=[dict(name=r['names'][q],hp=r['hp'][q],lane=r['lane'][q],
                 ready=bool(r['roles'][q] if r['phase']=='choose' else r['picks'][q]),
                 out=not alive(r,q),role=r['roles'][q] if r['phase']!='choose' or q==i else None,
                 online=online[q]) for q in range(4)]
    # Only the submitter sees the submitted action and target. Others get a ready flag.
    return dict({k:r[k] for k in ('id','rev','turn','phase','until','win','reason','last')},
                you=i,members=status,mine=r['picks'][i],left=r['left'][i],
                replay=r['id'] if r['phase']=='ended' and r.get('tape') and r.get('replay_actors') else None)

def try_match(c,now,online):
    names=c.execute('SELECT actor FROM team88_queue WHERE expires>? ORDER BY joined,actor LIMIT 80',(now,)).fetchall()
    actors=[]
    for (actor,) in names:
        if actor in online and not solo_busy(c,actor,now) and not load(c,actor,now)[0]:actors.append(actor)
        if len(actors)==4:break
    if len(actors)!=4:return
    r=new([online[k]['name'] for k in actors],now)
    r['replay_actors']=actors[:]
    c.execute('INSERT INTO team88_matches VALUES (?,?,?)',(r['id'],json.dumps(r),r['until']))
    for i,k in enumerate(actors):
        c.execute('INSERT INTO team88_seats VALUES (?,?,?)',(k,r['id'],i))
        c.execute('DELETE FROM team88_queue WHERE actor=?',(k,))

def view(c,t,now,online):
    r,i=load(c,t,now)
    queued=ticket(c,t,now)
    if not r and queued and t in online:
        try_match(c,now,online)
        r,i=load(c,t,now)
        queued=ticket(c,t,now)
    flags=[False]*4
    if r:
        for actor,seat in c.execute('SELECT actor,seat FROM team88_seats WHERE match_id=?',(r['id'],)):
            flags[seat]=actor==t or actor in online
    return dict(match=public(r,i,flags),ticket=queued,blocked=solo_busy(c,t,now),roles=ROLES,max_hp=HP,limit=LIMIT,now=now)

def action(c,t,s,a,now,online):
    k=a['kind']
    r,i=load(c,t,now)
    if k=='team88_queue':
        if r or solo_busy(c,t,now):fail('Сначала выйди из текущего режима арены.')
        c.execute('DELETE FROM team88_queue WHERE expires<=?',(now,))
        if not ticket(c,t,now):
            c.execute('INSERT INTO team88_queue VALUES (?,?,?) ON CONFLICT(actor) DO NOTHING',(t,now,now+TTL))
        # Expired old matches that no one returned to are safe to remove. No rating is written.
        for (mid,) in c.execute('SELECT id FROM team88_matches WHERE expires<? ORDER BY expires LIMIT 12',(now-86400,)).fetchall():
            drop(c,mid)
        return
    if k=='team88_unqueue':
        if r:fail('Матч уже найден.')
        c.execute('DELETE FROM team88_queue WHERE actor=?',(t,))
        return
    if not r or a.get('match')!=r['id'] or type(a.get('rev'))!=int or r['rev']!=a['rev']:
        fail('Раунд уже изменился.')
    if k=='team88_dismiss' and (r['phase']=='ended' or r['left'][i]):
        c.execute('DELETE FROM team88_seats WHERE actor=?',(t,))
        if not c.execute('SELECT 1 FROM team88_seats WHERE match_id=?',(r['id'],)).fetchone():drop(c,r['id'])
        return
    if k=='team88_leave' and r['phase']=='choose':
        r['left'][i]=True
        finish(r,now,None,'Один из игроков отказался до начала боя')
    elif k=='team88_leave' and r['phase']=='battle' and alive(r,i):
        r['left'][i]=True;r['hp'][i]=0;r['picks'][i]=None
        if not sum(r['hp'][:2]) or not sum(r['hp'][2:]):finish(r,now,winner(r),'Команда выбыла')
        elif all(r['picks'][q] or not alive(r,q) for q in range(4)):resolve(r,now)
    elif k=='team88_role' and r['phase']=='choose':
        role=a.get('role')
        if not isinstance(role,str) or role not in ROLES or r['roles'][i]:fail('Роль уже выбрана или не существует.')
        r['roles'][i]=role
        if all(r['roles']):r.update(phase='battle',rev=r['rev']+1,until=now+TURN)
    elif k=='team88_turn' and r['phase']=='battle' and alive(r,i) and r['picks'][i] is None:
        move,target=a.get('move'),a.get('target')
        if move=='strike':
            if type(target)!=int or not 0<=target<4 or i//2==target//2 or not alive(r,target):
                fail('Выбери живого противника.')
        elif move in ('cover','swap'):
            if not alive(r,i^1):fail('Напарник выбыл.')
            target=i^1
        elif move=='brace':target=i
        else:fail('Неизвестный приём.')
        r['picks'][i]=[move,target]
        if all(r['picks'][q] or not alive(r,q) for q in range(4)):resolve(r,now)
    else:fail('Ход уже принят или сейчас недоступен.')
    save(c,r)
