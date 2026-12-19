"""One-for-one exchanges. Both approvals refer to the exact same revision."""
import json, secrets, time
KINDS={'swap_open','swap_edit','swap_confirm','swap_cancel'}

def current(c,t):
    return c.execute('SELECT first_id,second_id,details FROM swaps WHERE (first_id=? OR second_id=?) AND expires>?',(t,t,int(time.time()))).fetchone()

def view(c,t):
    row=current(c,t)
    if not row:return None
    d=json.loads(row[2])
    if row[1]==t:
        for key in ('names','items','yes'):d[key].reverse()
    return d

def owned(s,id):
    item=next((x for x in s['loot'] if x['id']==id),None)
    if not item or item.get('crafted') or id in s['equipped_loot'].values():raise ValueError()
    return item

def apply(c,t,s,a,partner=None):
    k=a['kind']
    now=int(time.time())
    c.execute('DELETE FROM swaps WHERE expires<=?',(now,))
    row=current(c,t)
    if k=='swap_open':
        if row or not partner or partner==t or current(c,partner):raise ValueError()
        first,second=t,partner
        d=dict(items=[owned(s,a.get('item')),None],yes=[False,False],rev=secrets.token_hex(12))
    else:
        if not row:raise ValueError()
        first,second,data=row
        d=json.loads(data)
        if a.get('rev')!=d['rev']:raise ValueError()
        c.execute('DELETE FROM swaps WHERE first_id=?',(first,))
        if k=='swap_cancel':return
    i=int(t==second)
    other=first if i else second
    r=c.execute('SELECT state FROM players WHERE token=?',(other,)).fetchone()
    if not r:raise ValueError()
    o=json.loads(r[0])
    if s['region']!=o['region'] or not s['hp'] or not o['hp']:raise ValueError()
    players=[o,s] if i else [s,o]
    d['names']=[p['name'] for p in players]
    if k=='swap_edit':
        d['items'][i]=owned(s,a.get('item'))
        d.update(yes=[False,False],rev=secrets.token_hex(12))
    elif k=='swap_confirm':
        if not all(d['items']) or d['yes'][i]:raise ValueError()
        for p,item in zip(players,d['items']):
            if owned(p,item['id'])!=item:raise ValueError()
        d['yes'][i]=True
        if all(d['yes']):
            for j,p in enumerate(players):
                sent,received=d['items'][j],d['items'][1-j]
                if any(x['id']==received['id'] for x in p['loot']):raise ValueError()
                p['loot'].remove(sent)
                p['loot'].append(received)
                log=dict(side='swap',time=now,item=sent['name'],received=received['name'],id=d['rev'])
                p['deals']=(p.get('deals',[])+[log])[-20:]
                p['events']=(p['events']+['Обмен завершён · '+received['name']])[-60:]
            c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(o),other))
            return
    c.execute('INSERT INTO swaps VALUES (?,?,?,?)',(first,second,json.dumps(d),now+120))
