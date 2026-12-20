"""Private, read-only replays of already resolved rounds."""
import json
import re

MAX_LIST=12
KEEP=30*86400

def snapshot(c,m,mode):
    tape=m.get('tape')
    actors=m.get('replay_actors')
    ended=m.get('finished_at')
    if m['phase']!='ended' or not tape or not actors or ended is None:return
    key=m.get('replay_id',m['id'])
    if c.execute('SELECT 1 FROM arena_replay89 WHERE id=?',(key,)).fetchone():return
    p=dict(id=key,mode=mode,names=m['names'],roles=m['styles'] if mode=='solo' else m['roles'],
           stage=m.get('map','flanks'),board=m.get('replay_board'),ranked=bool(m.get('ranked')),season=m.get('season'),
           ended=ended,result=m['reason'],win=m['winner'] if mode=='solo' else m['win'],
           tape=tape,final=m['hp'])
    row=c.execute('INSERT INTO arena_replay89 VALUES (?,?,?) ON CONFLICT(id) DO NOTHING',(key,ended,json.dumps(p)))
    if not row.rowcount:return
    for i,actor in enumerate(actors):
        c.execute('INSERT INTO arena_replay89_members VALUES (?,?,?)',(key,actor,i))
    for (old,) in c.execute('SELECT id FROM arena_replay89 WHERE ended<? ORDER BY ended LIMIT 8',(ended-KEEP,)).fetchall():
        c.execute('DELETE FROM arena_replay89_members WHERE replay=?',(old,))
        c.execute('DELETE FROM arena_replay89 WHERE id=?',(old,))

def list_for(c,t,now):
    rows=c.execute('''SELECT r.payload,m.seat FROM arena_replay89 r JOIN arena_replay89_members m ON m.replay=r.id
        WHERE m.actor=? AND r.ended>=? ORDER BY r.ended DESC,r.id DESC LIMIT ?''',(t,now-KEEP,MAX_LIST))
    entries=[]
    for raw,seat in rows:
        p=json.loads(raw)
        entries.append(dict({k:p[k] for k in ('id','mode','names','ranked','season','ended','result','win')},
                            rounds=len(p['tape']),you=seat))
    return entries

def choose_key(tape,seat):
    # Pick a personal swing; if none, show the strongest team/overall exchange.
    def weight(frame):
        loss=[a-b for a,b in zip(frame['before'],frame['hp'])]
        focus=loss[seat]
        blocked=frame.get('blocked',[0]*len(loss))[seat]
        return (focus+blocked, sum(loss)+sum(frame.get('blocked',[])),frame['turn'])
    return max(range(len(tape)),key=lambda i:weight(tape[i]))

def detail(c,t,id,now):
    if not isinstance(id,str) or not re.fullmatch('[a-f0-9]{16}',id):return None
    row=c.execute('''SELECT r.payload,m.seat FROM arena_replay89 r JOIN arena_replay89_members m ON m.replay=r.id
        WHERE r.id=? AND m.actor=? AND r.ended>=?''',(id,t,now-KEEP)).fetchone()
    if not row:return None
    p=json.loads(row[0]);p['you']=row[1];p['key']=choose_key(p['tape'],p['you'])
    return p
