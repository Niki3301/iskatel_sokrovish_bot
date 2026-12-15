"""One three-hour watch per active region. Resolve missed watches once on return."""
import time
import realm

def status(c,s):
    z=s['region']
    period=int(time.time()//10800)
    row=c.execute('SELECT period,score FROM watches WHERE zone=?',(z,)).fetchone()
    if not row or row[0]<period:
        if row and row[1]<3:
            c.execute('UPDATE region_supply SET balance=balance-1 WHERE zone=? AND balance>0',(z,))
        c.execute('INSERT INTO watches VALUES (?,?,0) ON CONFLICT(zone) DO UPDATE SET period=excluded.period,score=0',(z,period))
        score=0
    else:score=row[1]
    return dict(period=period,zone=z,score=score,rare=(period+realm.ZONES.index(z))%9==0)

def help_region(c,s,a):
    w=status(c,s);z=s['region'];b=s['bell']
    if (w['score']>=3 or a.get('period')!=w['period'] or z!=a.get('zone')
        or b.get('watch')==w['period'] or not realm.near(s,0,0)):raise ValueError()
    if a.get('way')=='dust':
        realm.spend(b,'dust',6);score=2
    elif a.get('way')=='talk' and s['renown'].get(z,0)>=2:score=1
    elif a.get('way')=='stock':
        realm.spend(s['stock'],z,1);score=3
    else:raise ValueError()
    b['watch']=w['period']
    c.execute('UPDATE watches SET score=score+? WHERE zone=?',(score,z))
    saved=score+w['score']>=3
    if saved:
        c.execute('INSERT INTO region_supply VALUES (?,?) ON CONFLICT(zone) DO UPDATE SET balance=region_supply.balance+excluded.balance',(z,3 if w['rare'] else 1))
    b['report']='Застава спасена. Припасы доставлены.' if saved else f'Дозор усилен на {score}.'
    realm.note(s,'watch','Дозор',b['report'],dict(period=w['period']),aid=score,saved=saved)
