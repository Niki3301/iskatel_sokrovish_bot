"""Private party membership and a server-authoritative, cooperative survey."""
import json
from secrets import token_hex

ZONE = 'cradle'
TRAIL = (
    (0, 0, 'Костёр · взять карту дозора'),
    (1, 3, 'Ручей · сверить следы'),
    (6, 5, 'Круг Древнего зверя · зажечь сигнальный огонь'),
)
ACTIONS = frozenset(('party_invite', 'party_accept', 'party_decline', 'party_leave',
                     'party_trail_start', 'party_trail_mark'))
MAX_MEMBERS = 5


def group(c, token):
    row = c.execute(
        'SELECT g.id,g.run_id,g.step,g.marks FROM fellowships g '
        'JOIN fellowship_members m ON m.group_id=g.id WHERE m.actor=?', (token,)
    ).fetchone()
    if not row:
        return None
    gid, run, step, marks = row
    actors = [r[0] for r in c.execute(
        'SELECT actor FROM fellowship_members WHERE group_id=? ORDER BY seat', (gid,))]
    return gid, run, step, set(json.loads(marks)), actors


def view(c, t, state, online, now):
    current = group(c, t)
    invitations = []
    for sender, payload in c.execute(
        'SELECT i.sender,p.state FROM fellowship_invites i JOIN players p ON p.token=i.sender '
        'WHERE i.recipient=? AND i.expires>? ORDER BY i.expires DESC LIMIT 10', (t, now)):
        s = json.loads(payload)
        invitations.append(dict(id=s['public_id'], name=s['name']))
    if not current:
        return dict(leader=False, size=0, members=[], invites=invitations, trail=None)
    _, run, step, marks, actors = current
    members = []
    for key in actors:
        row = c.execute('SELECT state FROM players WHERE token=?', (key,)).fetchone()
        if not row:
            continue
        actor = state if key == t else json.loads(row[0])
        members.append(dict(id=actor['public_id'], name=actor['name'], level=1+actor.get('xp', 0)//30,
                            hp=actor['hp'], online=key==t or key in online, leader=key==actors[0],
                            marked=key in marks))
    trail = None
    if run:
        trail = dict(run=run, step=step, total=len(TRAIL), zone=ZONE, ready=len(marks),
                     mine=t in marks, done=step==len(TRAIL), point=TRAIL[step] if step<len(TRAIL) else None)
    return dict(leader=t==actors[0], size=len(actors), members=members, invites=[], trail=trail)


def at(s, step):
    x,y,_ = TRAIL[step]
    return (s['region']==ZONE and abs(s['x']-x)+abs(s['y']-y)<=1 and s['hp']>0
            and s.get('first_night')!='danger' and not s['echo'] and not s.get('moon') and not s['hunts']['run']
            and not s['bell']['battle'] and s['embers']['lane'] is None)


def action(c, t, s, a, online, now, migrate, note):
    kind=a['kind']
    current=group(c,t)
    if kind=='party_leave':
        if not current:
            raise ValueError()
        gid,run,step,_,actors=current
        c.execute('DELETE FROM fellowship_members WHERE actor=?',(t,))
        if len(actors)<=2:
            c.execute('DELETE FROM fellowship_members WHERE group_id=?',(gid,))
            c.execute('DELETE FROM fellowships WHERE id=?',(gid,))
        elif run and step<len(TRAIL):
            c.execute("UPDATE fellowships SET run_id=NULL,step=0,marks='[]' WHERE id=?",(gid,))
        return
    if kind=='party_invite':
        target=next((k for k,p in online.items() if p['id']==a.get('id')),None)
        if (not target or target==t or online[target]['region']!=s['region'] or group(c,target)
            or current and (current[4][0]!=t or len(current[4])>=MAX_MEMBERS
                            or current[1] and current[2]<len(TRAIL))):
            raise ValueError('Группа: приглашение сейчас недоступно.')
        c.execute('DELETE FROM fellowship_invites WHERE expires<=?',(now,))
        c.execute('INSERT INTO fellowship_invites VALUES (?,?,?) '
                  'ON CONFLICT(recipient,sender) DO UPDATE SET expires=excluded.expires',(target,t,now+60))
        return
    if kind in ('party_accept','party_decline'):
        for sender,payload in c.execute(
            'SELECT i.sender,p.state FROM fellowship_invites i JOIN players p ON p.token=i.sender '
            'WHERE i.recipient=? AND i.expires>? LIMIT 30',(t,now)):
            if json.loads(payload)['public_id']==a.get('id'):
                break
        else:
            raise ValueError('Группа: приглашение истекло.')
        if kind=='party_decline':
            c.execute('DELETE FROM fellowship_invites WHERE recipient=? AND sender=?',(t,sender))
            return
        leaders=group(c,sender)
        if (current or sender not in online or online[sender]['region']!=s['region']
            or leaders and (leaders[4][0]!=sender or len(leaders[4])>=MAX_MEMBERS
                            or leaders[1] and leaders[2]<len(TRAIL))):
            raise ValueError('Группа: пригласивший недоступен или группа полная.')
        if leaders:
            gid=leaders[0]
            seat=c.execute('SELECT MAX(seat) FROM fellowship_members WHERE group_id=?',(gid,)).fetchone()[0]+1
        else:
            gid=token_hex(12)
            c.execute("INSERT INTO fellowships VALUES (?,NULL,0,'[]')",(gid,))
            c.execute('INSERT INTO fellowship_members VALUES (?,?,0)',(sender,gid))
            seat=1
        c.execute('INSERT INTO fellowship_members VALUES (?,?,?)',(t,gid,seat))
        c.execute('DELETE FROM fellowship_invites WHERE recipient=?',(t,))
        return
    if not current:
        raise ValueError('Группа: сначала пригласи напарника.')
    gid,run,step,marks,actors=current
    if kind=='party_trail_start':
        if t!=actors[0] or len(actors)<2 or not at(s,0) or run and step<len(TRAIL):
            raise ValueError('Группа: лидер начинает у костра в Колыбели.')
        c.execute("UPDATE fellowships SET run_id=?,step=0,marks='[]' WHERE id=?",(token_hex(12),gid))
        return
    if not run or step>=len(TRAIL) or a.get('run')!=run or type(a.get('step'))!=int or a['step']!=step:
        raise ValueError('Группа: маршрут обновился.')
    if not at(s,step):
        raise ValueError('Группа: сначала подойди к отметке.')
    marks.add(t)
    ready = {}
    if marks.issuperset(actors):
        for key in actors:
            if key==t:
                other=s
            else:
                row=c.execute('SELECT state FROM players WHERE token=?',(key,)).fetchone()
                if not row or key not in online:
                    continue
                other=migrate(json.loads(row[0]))
            if at(other,step):
                ready[key]=other
    if len(ready)==len(actors):
        step+=1
        marks=set()
        if step==len(TRAIL):
            for key,other in ready.items():
                if not other.get('fellowship_trail_68'):
                    other['fellowship_trail_68']=True
                    other['xp']+=18
                    other['village']['supplies']+=4
                    note(other,'group_trail','Дозор','Тропа дозора пройдена: +18 опыта, +4 припаса.')
                if key!=t:
                    c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(other),key))
    c.execute('UPDATE fellowships SET step=?,marks=? WHERE id=?',(step,json.dumps(sorted(marks)),gid))
