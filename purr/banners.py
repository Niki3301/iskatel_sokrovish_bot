"""Public weekly guilds. One membership and one reward per account and week."""
import time
import realm

NAMES=('Дозор рассвета','Картографы луны','Мастера углей')
def week():
    return (int(time.time()//86400)+3)//7

def standings(c,s):
    period=week()
    teams=[dict(name=n,score=0,members=0) for n in NAMES]
    for team,total,count in c.execute('SELECT team,SUM(score),COUNT(*) FROM banners WHERE period=? GROUP BY team',(period,)):
        teams[team].update(score=total,members=count)
    row=c.execute('SELECT team,score,claimed FROM banners WHERE period=? AND actor=?',(period,s['public_id'])).fetchone()
    return dict(period=period,teams=teams,team=row[0] if row else None,score=row[1] if row else 0,claimed=bool(row and row[2]))

def contribute(c,s,n):
    if n and c is not None:
        c.execute('UPDATE banners SET score=score+? WHERE period=? AND actor=?',(n,week(),s['public_id']))

def run(c,s,a):
    b=standings(c,s)
    if a.get('period')!=b['period']:raise ValueError()
    team=a.get('team')
    if a.get('op')=='join':
        if type(team)!=int or not 0<=team<len(NAMES) or b['team'] is not None:raise ValueError()
        c.execute('INSERT INTO banners VALUES (?,?,?,0,0)',(b['period'],s['public_id'],team))
        realm.note(s,'banner',NAMES[team],'До понедельника ты в гильдии «'+NAMES[team]+'»')
    elif a.get('op')=='claim':
        if b['team'] is None or b['score']<5 or b['claimed'] or b['teams'][b['team']]['score']<30:raise ValueError()
        c.execute('UPDATE banners SET claimed=1 WHERE period=? AND actor=?',(b['period'],s['public_id']))
        s['village']['supplies']+=6;s['bell']['dust']+=30
        realm.note(s,'banner',NAMES[b['team']],'Общий сундук · 6 припасов и 30 пыли',dict(week=b['period']),dust=30,supplies=6)
    else:raise ValueError()
