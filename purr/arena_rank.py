"""Private ranked queue and an atomic, write-once ledger for the live arena."""
from math import floor
import season88

TTL = 180
PLACEMENTS = 5
MIN_TURNS = 3
DAILY_PAIRS = 2
DEFAULT = 1000

def ticket(c,t,now):
    row=c.execute('SELECT joined,expires FROM arena_queue WHERE actor=?',(t,)).fetchone()
    return dict(joined=row[0],expires=row[1]) if row and row[1]>now else None

def queue(c,t,now):
    for (actor,) in c.execute('SELECT actor FROM arena_queue WHERE expires<=? ORDER BY expires LIMIT 50',(now,)).fetchall():
        unqueue(c,actor)
    if not ticket(c,t,now):
        c.execute('INSERT INTO arena_queue VALUES (?,?,?) ON CONFLICT(actor) DO UPDATE SET joined=excluded.joined,expires=excluded.expires',
                  (t,now,now+TTL))

def unqueue(c,t):
    c.execute('DELETE FROM arena_queue WHERE actor=?',(t,))

def pool(c,now):
    # The server never creates a stand-in. Short-lived tickets survive a normal reload.
    return c.execute('SELECT actor,joined FROM arena_queue WHERE expires>? ORDER BY joined,actor LIMIT 80',(now,)).fetchall()

def stat(c,t,season=None):
    if season is None:
        row=c.execute('SELECT score,games,wins,draws FROM arena_rank_stats WHERE actor=?',(t,)).fetchone()
    else:
        row=c.execute('SELECT score,games,wins,draws FROM arena_season_stats WHERE season=? AND actor=?',(season,t)).fetchone()
    return dict(zip(('score','games','wins','draws'),row or (DEFAULT,0,0,0)))

def pair_limit(c,a,b,now):
    a,b=sorted((a,b))
    return c.execute('SELECT COUNT(*) FROM arena_rank_games WHERE first_id=? AND second_id=? AND day=? AND counted=1',
                     (a,b,int(now//86400))).fetchone()[0]>=DAILY_PAIRS

def choose(c,t,presence,now):
    season=season88.current(now)['id']
    mine=stat(c,t,season)
    for k,j in pool(c,now):
        if k==t or k not in presence:continue
        other=stat(c,k,season)
        # Matchmaking starts tighter and widens in a sparsely populated test queue.
        band=min(650,150+125*int((now-j)//15))
        if abs(mine['score']-other['score'])<=band:
            return k
    return None

def tally(a,b,winner):
    if winner not in (0,1,None):raise ValueError()
    k=36 if min(a['games'],b['games'])<PLACEMENTS else 24
    expected=1/(1+10**(max(-800,min(800,b['score']-a['score']))/400))
    actual=.5 if winner is None else float(winner==0)
    d=floor(k*(actual-expected)+.5)
    d=max(-a['score'],min(b['score'],d))
    return (d,-d)

def history(c,t,season=None,older=False):
    base="""SELECT g.id,g.ended,g.map,g.reason,g.counted,g.note,g.turns,p.opponent,p.outcome,p.delta,p.score,p.advice,x.season
        FROM arena_rank_log p JOIN arena_rank_games g ON g.id=p.match_id
        LEFT JOIN arena_season_matches x ON x.match_id=g.id WHERE p.actor=?"""
    tail=' ORDER BY g.ended DESC,g.id DESC LIMIT 10'
    if season is None:rows=c.execute(base+tail,(t,)).fetchall()
    elif older:rows=c.execute(base+' AND (x.season IS NULL OR x.season<>?)'+tail,(t,season)).fetchall()
    else:rows=c.execute(base+' AND x.season=?'+tail,(t,season)).fetchall()
    cols=('id','ended','map','reason','counted','note','turns','opponent','outcome','delta','score','advice','season')
    return [dict(zip(cols,row)) for row in rows]

def mark(stats):
    if stats['games']<PLACEMENTS:return ''
    return '◆ Грань грозы' if stats['wins']>=15 else '◇ Коготь арены' if stats['wins']>=5 else '◈ Печать арены'

def view(c,t,now):
    window=season88.current(now)
    sid=window['id']
    record=stat(c,t,sid)
    board=[dict(name=name,score=score,mark=mark(dict(games=games,wins=wins))) for name,score,games,wins in c.execute(
        'SELECT name,score,games,wins FROM arena_season_stats WHERE season=? AND games>=? ORDER BY score DESC,actor LIMIT 10',(sid,PLACEMENTS))]
    badges=[]
    prior=c.execute('SELECT season,games,wins FROM arena_season_stats WHERE actor=? AND season<>? AND games>=? ORDER BY CAST(season AS INTEGER) DESC LIMIT 12',
                    (t,sid,PLACEMENTS)).fetchall()
    for season,games,wins in prior:
        badges.append(dict(season=season,mark=mark(dict(games=games,wins=wins))))
    legacy=mark(stat(c,t))
    if legacy:badges.append(dict(season=None,mark=legacy))
    return dict(board=board,mark=mark(record),ticket=ticket(c,t,now),calibration=min(PLACEMENTS,record['games']),
                placements=PLACEMENTS,score=record['score'] if record['games']>=PLACEMENTS else None,
                games=record['games'],wins=record['wins'],draws=record['draws'],season=window,badges=badges,
                history=history(c,t),seasonHistory=history(c,t,sid),olderHistory=history(c,t,sid,older=True))

def advice(m,i):
    # Pick a concrete event, not an inference from a random outcome.
    worst=m.get('worst',[None,None])[i]
    if worst:
        turns, damage, move, mitigated=worst
        hints={
            'rake':'Серия проходит через перехват. Против серии лучше блок или шаг из зоны удара.',
            'pounce':'Рывку нужна прямая. Шагни в сторону или закройся блоком.',
            'riposte':'После перехвата Страж достаёт с двух клеток. Не оставайся на одной прямой.',
            'ambush':'Эхо может зайти за спину. Следи за свободной клеткой за собой и держи блок.',
            'bash':'Толчок работает рядом. Держи дистанцию, если за тобой свободная клетка.',
            'strike':'Обычный удар достаёт только рядом. Шагни из соседней клетки или блокируй.',
        }
        note=hints.get(move,'Попробуй блок или смену клетки.')
        if mitigated:note='Блок снизил этот урон. Чтобы не получить его вовсе, смени клетку.'
        return f'Ход {turns}: получил {damage} урона. '+note
    if m['reason']=='Время вышло':return 'Следи за таймером. Ход считается только после отправки кнопкой.'
    return 'Урона в этом бою не получил. На открытой арене пробуй заходить сбоку.'

def record(c,m,now):
    if not m.get('ranked') or m['phase']!='ended':return
    if c.execute('SELECT 1 FROM arena_rank_games WHERE id=?',(m['id'],)).fetchone():return
    seats=c.execute('SELECT actor FROM arena_seats WHERE match_id=? ORDER BY seat',(m['id'],)).fetchall()
    if len(seats)!=2:return
    a,b=(r[0] for r in seats)
    first,second=sorted((a,b))
    note=''
    if m['turn']<MIN_TURNS:note='Меньше трёх разыгранных ходов.'
    elif m.get('abandoned_both'):note='Оба игрока пропустили ход.'
    elif not all(m.get('attacks',[0,0])) or m.get('total_damage',0)<8:note='Обоим нужно провести атаку; за бой должно пройти хотя бы 8 урона.'
    elif pair_limit(c,a,b,now):note='Лимит: два зачётных матча с этим соперником за сутки по UTC.'
    counted=int(not note)
    c.execute('INSERT INTO arena_rank_games VALUES (?,?,?,?,?,?,?,?,?,?)',
              (m['id'],first,second,int(now//86400),now,m['map'],m['reason'],counted,note,m['turn']))
    sid=m.get('season')
    if sid is not None:
        c.execute('INSERT INTO arena_season_matches VALUES (?,?)',(m['id'],sid))
    stats=[stat(c,t,sid) for t in (a,b)]
    deltas=tally(*stats,m['winner']) if counted else (0,0)
    for i,t in enumerate((a,b)):
        score=stats[i]['score']+deltas[i]
        outcome='draw' if m['winner'] is None else 'win' if m['winner']==i else 'loss'
        c.execute('INSERT INTO arena_rank_log VALUES (?,?,?,?,?,?,?)',
                  (m['id'],t,m['names'][1-i],outcome,deltas[i],score,advice(m,i)))
        if counted:
            values=(t,m['names'][i],score,stats[i]['games']+1,stats[i]['wins']+int(outcome=='win'),
                    stats[i]['draws']+int(outcome=='draw'))
            if sid is None:
                c.execute("""INSERT INTO arena_rank_stats VALUES (?,?,?,?,?,?) ON CONFLICT(actor)
                         DO UPDATE SET name=excluded.name,score=excluded.score,games=excluded.games,wins=excluded.wins,draws=excluded.draws""",values)
            else:
                c.execute("""INSERT INTO arena_season_stats VALUES (?,?,?,?,?,?,?) ON CONFLICT(season,actor)
                         DO UPDATE SET name=excluded.name,score=excluded.score,games=excluded.games,wins=excluded.wins,draws=excluded.draws""",
                          (sid,*values))
