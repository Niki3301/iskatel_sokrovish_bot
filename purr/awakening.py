"""Wildlife tactics. All times and outcomes are calculated on the server."""
import ranges, terrain

# IDs are also row numbers across the three fauna sheets. Keep them stable.
SPECIES=(
    ('Моховой волк','bite'), ('Бронекабан','ram'), ('Аметистовый паук','web'),
    ('Изумрудная кобра','venom'), ('Бурый страж','crush'), ('Дух метели','phase'),
    ('Енот-разбойник','ambush'), ('Седой командир','howl'), ('Огненный тритон','burn'),
    ('Лунный ушан','drain'), ('Снежный барс','rip'), ('Ворон дозора','alarm'))
ORDER=(0,1,7,2,3,4,6,5,8,9,10,11)

def identify(m,zone,i):
    if m.get('opener') or m.get('shade') or 'species' in m or 'breed' in m:return
    # Rotate the patrol without changing positions or the saved outer grounds IDs.
    b=ORDER[(i+zone*5)%12]
    m.update(breed=b,name=('Дозорный · ' if i>=8 else '')+SPECIES[b][0])
    if m.get('elite'):m['name']='Вожак · '+m['name']

def dist(a,b):return abs(a['x']-b['x'])+abs(a['y']-b['y'])

def signal(s,m):
    for ally in s['pack']:
        if ally is not m and 'breed' in ally and ally['hp'] and dist(m,ally)<=6 and not ally.get('opener'):
            ally['called']=max(ally.get('called',0),4)

# Ordinary patrol encounters only; older saved windups and special modes
# keep their original response until the server prepares a fresh attack.
COUNTERS65={
    'ram':'dodge','rip':'dodge','phase':'dodge','venom':'dodge',
    'web':'block','crush':'block','drain':'block','burn':'block',
    'howl':'interrupt','alarm':'interrupt','ambush':'dodge',
}
def telegraph(s,m,now):
    m.pop('tell',None)
    pattern=m['pattern']
    if (pattern not in COUNTERS65 or m.get('breed') is None or m.get('opener')
            or m.get('shade') or m.get('elite') or s['hunts']['run'] or s['watch']['raid']):
        return
    feint=pattern=='ambush' and m['turn']%2==0
    if feint:m['strike']+=.63
    m['tell']=dict(counter=COUNTERS65[pattern],fake=round(now+.8,3) if feint else 0,
                   duration=m['strike']-now)

def retreating(m):
    return m['beat']<=m.get('withdraw_until',-1)

def plan(s,m,d,shield,raid):
    """Return a movement order and optional goal. Attack checks take priority."""
    b=m.get('breed')
    if b is None or raid or m.get('opener'):return None,None
    if not shield and d<=4:
        if m.get('elite') or b==0 and d<=3:signal(s,m)
        # A caller now needs to finish the howl, rather than silently ringing
        # the alarm from the edge of the screen.
        if b in (3,6) and not m.get('revealed'):
            if d>2:return 'hide',None
            m.update(revealed=True,called=4)
            signal(s,m)
            s['events'].append('Засада · '+m['name'])
        if b==5 and 2<=d<=4 and m['beat']>=m.get('phase_ready',0):
            if m['mode']=='mist':
                m['phase_ready']=m['beat']+5
                dx,dy=s.get('heading',[1,0])
                return 'phase',(s['x']-dx,s['y']-dy)
            return 'mist',None
        if b==1 and d in (3,4) and (s['x']==m['x'] or s['y']==m['y']):
            return 'rush',None
    if b==4 and not m.get('called'):
        x,y=m.setdefault('territory',[m['x'],m['y']])
        if abs(s['x']-x)+abs(s['y']-y)>4:return 'guard',(x,y)
    # Wild predators pursue prey away from the player, never quest actors or raiders.
    if d>4 and not m.get('called') and b in (0,4,10):
        ids=(s['watch']['raid'] or {}).get('ids',[])
        prey=min((a for a in s['pack'] if a.get('breed') in (2,3,8,9,11)
                  and a['hp'] and not a.get('elite') and not a.get('opener')
                  and a['id'] not in ids and dist(a,s)>3 and dist(m,a)<=4),
                 key=lambda a:dist(a,m),default=None)
        if prey:
            if dist(m,prey)==1:return 'hunt',prey
            return 'stalk',(prey['x'],prey['y'])
    return None,None

def special_move(s,m,order,goal,allowed,now):
    if order=='hunt':
        goal['hp']=max(0,goal['hp']-6)
        goal.update(mode='flee' if goal['hp'] else 'gone',strike=0,respawn=now+55)
        m.update(mode='hunt',quarry=goal['id'])
        return True
    if order in ('mist','hide'):
        m.update(mode=order)
        return True
    if order=='phase' and allowed(*goal):
        m.update(x=goal[0],y=goal[1],mode='phase')
        return True
    if order=='rush':
        dx=(s['x']>m['x'])-(s['x']<m['x'])
        dy=(s['y']>m['y'])-(s['y']<m['y'])
        if all(allowed(m['x']+n*dx,m['y']+n*dy) for n in (1,2)):
            m.update(x=m['x']+2*dx,y=m['y']+2*dy,mode='rush')
            return True
    return False

def impact(s,m,damage,now):
    pattern=m.get('pattern')
    if pattern=='web':s['web_until']=now+4
    if pattern=='venom':s['venom']=dict(ticks=3,expires=now+9)
    if pattern=='drain':s['energy']=max(0,s['energy']-7)
    if pattern=='alarm':signal(s,m)
    return damage+{'burn':4,'crush':5,'ambush':3,'phase':3}.get(pattern,0)

def venom(s,now,shield):
    poison=s.get('venom')
    if not poison:return
    if shield or poison['expires']<now or not poison['ticks']:
        s.pop('venom',None)
        return
    poison['ticks']-=1
    s['hp']=max(1,s['hp']-2)

def break_guard(s,m,now,safe,push=True):
    m.update(stun=now+2.6,mode='stun',strike=0,broken=now+5)
    hit=s['wild_hit']
    hit['broken']=True
    if not push or m.get('opener') or m.get('elite') or dist(s,m)!=1:return
    x,y=2*m['x']-s['x'],2*m['y']-s['y']
    if (ranges.inside(m,x,y) and not safe(s['region'],x,y) and not terrain.blocked(s['region'],x,y)
        and not any(a['hp'] and (a['x'],a['y'])==(x,y) for a in s['pack'])):
        m.update(x=x,y=y)
        hit['push']=True

def auto_allowed(s,m):
    return not (m.get('opener') or m.get('elite') or m.get('shade') or s['hp']<=30
                or s.get('first_night')=='danger' or s['watch']['raid'] or s['bell']['battle']
                or s['hunts']['run'] or s.get('moon') or s['echo'] or s['embers']['lane'] is not None)
