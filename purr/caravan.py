"""Daily shared supply run. Caller holds the same transaction as player state."""
import realm

def view(c,s):
    day=s['daily']['day']
    count=c.execute('SELECT COUNT(*) FROM caravan WHERE day=? AND zone=?',(day,s['region'])).fetchone()[0]
    return dict(day=day,zone=s['region'],count=count)

def run(c,s,a):
    z=s['region'];day=s['daily']['day'];p=s['public_id']
    if (not s['hp'] or s.get('moon') or s['embers']['lane'] is not None or
        not realm.near(s,0,0) or a.get('day')!=day or a.get('zone')!=z):raise ValueError()
    row=c.execute('SELECT zone,claimed FROM caravan WHERE day=? AND actor=?',(day,p)).fetchone()
    if a['kind']=='caravan_give':
        if row or s.get('convoy_day')==day:raise ValueError()
        item=a.get('item')
        if item=='herb':s['inventory'].remove('Лечебная трава')
        elif item=='fish':realm.spend(s['stock'],'fish',1)
        elif item=='ore':realm.spend(s['stock'],z,1)
        else:raise ValueError()
        c.execute('INSERT INTO caravan VALUES (?,?,?,0)',(day,p,z))
        s.update(convoy_day=day,convoy_zone=z)
        s['xp']+=6
        realm.learn(s,'donate')
        complete=view(c,s)['count']==2
        if complete:
            c.execute('INSERT INTO region_supply VALUES (?,1) ON CONFLICT(zone) DO UPDATE SET balance=region_supply.balance+1',(z,))
        realm.note(s,'caravan','Караван','Караван снаряжён · припасы региона +1' if complete else 'Груз передан каравану · +6 опыта',
                   {'day':day,'item':item},xp=6,supply=int(complete))
    elif a['kind']=='caravan_claim':
        if not row or row[0]!=z or row[1] or view(c,s)['count']<2 or s.get('convoy_paid')==day:raise ValueError()
        c.execute('UPDATE caravan SET claimed=1 WHERE day=? AND actor=?',(day,p))
        s['convoy_paid']=day
        s['coins']+=12;s['essence']+=1
        realm.note(s,'caravan','Караван','Караван вернулся · +12 монет и 1 эссенция',{'day':day},coins=12,essence=1)
    else:raise ValueError()
    s['events']=s['events'][-60:]
