"""Outer hunting grounds. Spawn order and species IDs are save-file data."""
import secrets
import realm

CAMPS=(('Бор шипов',0,-17),('Гремящий кряж',17,0),('Соляная заводь',0,17),('Двор затмений',-17,0))
# name, atlas row, vitality, tactic, detection distance
KINDS=(
 ('Мохолап',8,30,'ambush',2),('Терновый секач',9,44,'ram',4),
 ('Сыч-дозорный',10,27,'howl',6),('Рысь-крапинка',14,34,'rip',4),('Олень снов',0,78,'bloom',5),
 ('Искрохвост',12,35,'burn',4),('Медный саблезуб',6,45,'rip',4),
 ('Скальный гриф',13,32,'howl',6),('Базальтовый вепрь',9,54,'ram',3),('Гора в шрамах',4,92,'shell',5),
 ('Крысолов отмели',11,30,'ambush',2),('Солёный змей',3,45,'drain',4),
 ('Барс прибоя',2,43,'rip',4),('Чайка глубин',13,32,'howl',6),('Гребень шторма',7,84,'surge',5),
 ('Сумрачный ловчий',5,42,'drain',4),('Слепой клык',8,39,'ambush',2),
 ('Угольная грива',1,48,'burn',5),('Стеклянная рысь',14,42,'rip',4),('Пожиратель лун',15,103,'surge',6))
SPOTS=tuple((x+dx,y+dy) for _,x,y in CAMPS for dx,dy in ((-2,0),(2,0),(0,2),(0,-2),(0,0)))
WALLS=tuple((x,y) for e in (-20,-15,15,20) for a in (-18,-13,-9,-5,5,9,13,18) for x,y in ((e,a),(a,e)))
TIERS=(10,30,50,100)

def spawn(idx,n):
    name,art,hp,trait,radius=KINDS[n]
    x,y=SPOTS[n]
    hp+=idx*4
    return dict(id=secrets.token_hex(6),name=name,slot=(8,9,10,13,11)[n%5],art=art,
        species=n,trait=trait,elite=n%5==4,x=x,y=y,hp=hp,max=hp,mode='roam',strike=0,turn=0,beat=0)

def expand(s):
    if s['hunts']['run'] or len(s['pack'])!=12 or max(abs(s['x']),abs(s['y']))<=12:return
    idx=realm.ZONES.index(s['region'])
    for n in range(len(KINDS)):
        m=spawn(idx,n)
        s['pack'].append(m)
    s['events'].append('За дозором · четыре стаи охраняют свои земли')

def sense(s,m,d,shield,raid):
    if 'species' not in m:return
    n=m['species'];_,x,y=CAMPS[n//5]
    if shield or raid or d>KINDS[n][4] or abs(s['x']-x)+abs(s['y']-y)>10:return
    if m['trait']=='ambush' and not m.get('revealed'):
        m['revealed']=True
        s['events'].append('Засада! '+m['name']+' зовёт стаю')
    m['called']=3
    if m['elite'] or m['trait'] in ('howl','ambush'):
        for other in s['pack']:
            if other.get('species',-5)//5==n//5 and other['hp']:other['called']=4

def inside(m,x,y):
    if 'den' in m:
        u,v=m['den']
        return abs(x-u)+abs(y-v)<=6 and max(abs(x),abs(y))>21
    if 'species' not in m:return max(abs(x),abs(y))<=12 or m.get('shade')
    _,a,b=CAMPS[m['species']//5]
    return abs(x-a)+abs(y-b)<=7 and max(abs(x),abs(y))>12

def incoming(s,m,dmg):
    trait=m.get('trait')
    if trait=='drain':s['energy']=max(0,s['energy']-6)
    if trait=='burn':dmg+=4
    if trait=='surge' and m['hp']*2<m['max']:dmg+=7
    if trait=='bloom':m['hp']=min(m['max'],m['hp']+6)
    return dmg

def chain(s,m,damage,now):
    if damage<=0:return damage
    h=s['hunts'];c=h.get('chain',{})
    count=c.get('count',0)+1 if 0<=now-c.get('at',-100)<8 else 1
    h['chain']=dict(count=count,at=now)
    h['stats']['chain']=max(count,h['stats'].get('chain',0))
    tier=sum(count>=n for n in TIERS)
    if count in TIERS:
        s['energy']=min(100,s['energy']+8)
        s['events'].append(f'Серия ×{count} · +8 энергии')
    if m.get('trait')=='shell' and m.get('stun',0)<=now:damage=max(1,damage*2//3)
    if s.get('first_night') in ('kill','spare') and not m.get('shade'):damage+=2
    return damage+tier*2

def record(s,m):
    seen=s['hunts'].setdefault('tracks',[])
    if m['species'] not in seen:
        seen.append(m['species'])
        s['bell']['dust']+=3
        realm.note(s,'track',m['name'],'Новый след · +3 пыли',dict(species=m['species']),dust=3)

CACHES=((-18,-18),(18,-18),(18,18),(-18,18))
def discover(s):
    xy=s['x'],s['y']
    if not s['hp'] or s['hunts']['run'] or xy not in CACHES:return
    seen=s['hunts'].setdefault('caches',{}).setdefault(s['region'],[])
    key=CACHES.index(xy)
    if key in seen:return
    seen.append(key)
    s['bell']['dust']+=5
    s['village']['supplies']+=2
    realm.note(s,'cache','Тайник дозора','Тайник дозора · +5 пыли, +2 припаса',dict(cache=key),dust=5,supplies=2)
