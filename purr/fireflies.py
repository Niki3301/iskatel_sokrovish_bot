"""Permanent adventure track. Only free rewards change the economy."""
import secrets
import realm

LEVELS = (10, 30, 55, 85, 120, 160, 205, 255)
FREE = (('coins',10), ('dust',8), ('essence',1), ('coins',25),
        ('dust',15), ('essence',2), ('coins',40), ('wisp',1))
LEVELS+=tuple(255+40*n+2*n*(n-1) for n in range(1,43))
FREE+=tuple((('dust',8+n//3),('coins',15+n),('essence',1+n//15))[n%3] for n in range(42))
WHEEL = (('coins',8), ('dust',4), ('coins',12), ('essence',1), ('coins',18), ('dust',7))
NAMES = dict(coins='монет', dust='пыли', essence='эссенции', wisp='Светлячок')

def init(s):
    s.setdefault('lantern',dict(points=0,claimed=[],spin_day=-1,slot=None))
    return s

def view(s):
    def label(pair):
        k,n=pair
        return f'+{n} {NAMES[k]}' if k!='wisp' else NAMES[k]
    return dict(levels=LEVELS,free=list(map(label,FREE)),wheel=list(map(label,WHEEL)))

def progress(s,kind,before):
    book=s['lantern']
    d=s['daily']
    score={'contract':20,'sunrise':10,'wheel':5}.get(kind,0)
    if d['resolve']>before:score+=5
    if kind=='village':score+=3
    if kind=='hunt_reward':score+=5
    book['points']=min(LEVELS[-1],book['points']+score)

def run(s,a):
    book=s['lantern']
    day=s['daily']['day']
    if a['kind']=='wheel':
        if a.get('day')!=day or book['spin_day']>=day:raise ValueError()
        slot=secrets.randbelow(len(WHEEL))
        book.update(slot=slot,spin_day=day)
        key,n=WHEEL[slot]
        event='Колесо светлячков'
        condition=dict(day=day,slot=slot)
    else:
        tier=a.get('tier')
        if type(tier)!=int or not 0<=tier<len(LEVELS):raise ValueError()
        if book['points']<LEVELS[tier] or tier in book['claimed']:raise ValueError()
        book['claimed'].append(tier)
        key,n=FREE[tier]
        event='Тропа огней'
        condition=dict(tier=tier)
    if key=='dust':s['bell']['dust']+=n
    elif key!='wisp':s[key]+=n
    realm.note(s,a['kind'],event,event+' · '+(NAMES[key] if key=='wisp' else f'+{n} {NAMES[key]}'),condition,**{key:n})
