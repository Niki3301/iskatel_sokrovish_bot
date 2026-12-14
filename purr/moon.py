"""Dream battles use a separate health pool. Only first clears affect the world."""
import secrets
import realm

def wave(z,n):
    idx=realm.ZONES.index(z)
    boss=next((b['id'] for b in realm.BOSSES if b['zone']==z),idx)
    return dict(wave=n,enemy=[(boss+5)%16,(boss+11)%16,boss][n],hp=32+16*n+idx*2,turn=0)

def run(s,a):
    z=s['region']
    if not s['hp'] or not realm.near(s,0,0) or s['embers']['lane'] is not None:raise ValueError()
    m=s.get('moon')
    if a['kind']=='moon_start':
        if m:raise ValueError()
        s['moon']=dict(id=secrets.token_hex(6),step=0,life=72,focus=0,perks=[],phase='fight',
                       pattern=secrets.randbelow(3),**wave(z,0))
        return
    if not m or type(a.get('step'))!=int or a['step']!=m['step'] or a.get('id')!=m['id']:raise ValueError()
    move=a.get('move')
    if move=='exit':
        s['moon']=None
        return
    perks=m['perks']
    if m['phase']=='gift':
        if move not in ('thorn','spring','frost') or move in perks:raise ValueError()
        perks.append(move)
        if move=='spring':m['life']=min(72,m['life']+22)
        m.update(wave(z,m['wave']+1),phase='fight')
    elif m['phase']=='fight':
        heavy=(m['turn']+m['pattern']+m['wave'])%3==2
        harm=22 if heavy else 7
        if move=='cut':
            power=14+(5 if 'thorn' in perks else 0)
            m['focus']=min(3,m['focus']+1)
        elif move=='parry':
            power=18 if heavy else 2
            harm=0 if heavy else 4
            if heavy:m['focus']=min(3,m['focus']+2)
        elif move=='burst' and m['focus']==3:
            power=32;harm=0;m['focus']=0
        else:raise ValueError()
        m['hp']=max(0,m['hp']-power)
        m['turn']+=1
        if m['hp']:
            m['life']=max(0,m['life']-max(0,harm-(3 if 'frost' in perks else 0)))
            if not m['life']:m['phase']='lost'
        elif m['wave']<2:m['phase']='gift'
        else:m['phase']='oath'
    elif m['phase']=='oath' and move in ('free','keep'):
        m['phase']='won'
        m['first']=z not in s['moons']
        if m['first']:
            s['moons'][z]=move
            s['xp']+=24
            if move=='free':
                s['mercy']+=1;s['reputation']+=2
                s['inventory'].append('Зелье восстановления')
            else:
                s['essence']+=2;s['shadow']+=1
            realm.learn(s,'help' if move=='free' else 'steal')
            realm.note(s,'moon',realm.BOSSES[m['enemy']]['name'],
                       'Зов Луны · '+('дух освобождён' if move=='free' else 'искра присвоена'),
                       {'path':list(perks),'oath':move},xp=24,reputation=2 if move=='free' else 0,
                       essence=2 if move=='keep' else 0)
    else:raise ValueError()
    m['step']+=1
