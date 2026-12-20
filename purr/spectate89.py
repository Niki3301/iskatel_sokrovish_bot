"""Opt-in, delayed read-only broadcast for a single friendly duel."""
import json
import re
from secrets import token_hex

DELAY=20
TAIL=180

def consent(m,seat,allow):
    if (m.get('ranked') or type(allow)!=bool or seat not in (0,1)
        or m['phase'] not in ('choose','battle','ended') or m['phase']=='ended' and allow):
        raise ValueError('Арена: зрители доступны только в текущем дружеском бою.')
    flags=m.setdefault('watch_flags',[False,False])
    flags[seat]=allow
    if all(flags):
        if not m.get('watch_code'):m['watch_code']=token_hex(8)
    else:m.pop('watch_code',None)

def menu(m,seat):
    if m.get('ranked') or m['phase']=='invite':return None
    flags=m.get('watch_flags',[False,False])
    if m['phase']=='ended' and not any(flags):return None
    return dict(mine=flags[seat],both=all(flags),code=m.get('watch_code') if all(flags) else None,delay=DELAY)

def sync(c,m):
    code=m.get('watch_code')
    if not code or m.get('ranked') or not all(m.get('watch_flags',[])):
        # No stream is ever made public by default; a revocation unpublishes at once.
        if 'watch_flags' in m:c.execute('DELETE FROM arena_watch89 WHERE match_id=?',(m['id'],))
        return
    ended=m.get('finished_at') if m['phase']=='ended' else None
    tiles=(m.get('replay_board') or ())
    frames=[{k:f[k] for k in ('turn','at','before','hp','from_pos','pos','actions','counters','hits')}
            for f in m.get('tape',[]) if 'at' in f]
    if ended is None:
        expires=m['until']+TAIL
    else:
        expires=ended+TAIL
    payload=dict(names=m['names'],stage=m['map'],board=tiles,ended=ended,tape=frames)
    if ended is not None:payload.update(reason=m['reason'],win=m['winner'])
    c.execute('''INSERT INTO arena_watch89 VALUES (?,?,?,?) ON CONFLICT(match_id)
               DO UPDATE SET code=excluded.code,details=excluded.details,expires=excluded.expires''',
              (m['id'],code,json.dumps(payload),expires))
    # Keep expired data bounded during normal activity.
    cleanup=(ended if ended is not None else m['until'])-TAIL-3600
    for (old,) in c.execute('SELECT match_id FROM arena_watch89 WHERE expires<? ORDER BY expires LIMIT 8',(cleanup,)).fetchall():
        c.execute('DELETE FROM arena_watch89 WHERE match_id=?',(old,))

def view(c,code,now):
    if not isinstance(code,str) or not re.fullmatch('[a-f0-9]{16}',code):return None
    row=c.execute('SELECT details FROM arena_watch89 WHERE code=? AND expires>?',(code,now)).fetchone()
    if not row:return None
    d=json.loads(row[0]);cutoff=now-DELAY
    # Deliberately whitelist only delayed facts. No current status, picks, ready
    # flags, health, timers, identity tokens, or number of withheld frames.
    result=dict(delay=DELAY,names=d['names'],stage=d['stage'],board=d['board'],
                tape=[{k:f[k] for k in f if k!='at'} for f in d['tape'] if f['at']<=cutoff],
                ended=d['ended'] is not None and d['ended']<=cutoff)
    if result['ended']:result.update(reason=d['reason'],win=d['win'])
    return result
