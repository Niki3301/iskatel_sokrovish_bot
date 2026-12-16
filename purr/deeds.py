"""Stable achievement IDs. Show only the next unclaimed rank for each discipline."""
import realm
import hunt

SERIES=(
 ('steps','Дороги',(10,50,100,300,800,1500)),
 ('fish','Рыбалка',(1,3,7,15,30,60)),
 ('prospect','Добыча руды',(1,3,7,15,30,60)),
 ('discover','Тайны земель',(1,2,4,6,9,12)),
 ('build','Строительство',(1,3,5,8,12,15)),
 ('harvest','Урожаи',(1,3,7,12,20,30)),
 ('collect','Экспедиции',(1,3,6,10,20,40)),
 ('temper','Закалка',(1,2,5,10,20,40)),
 ('brew','Зельеварение',(1,2,4,8,16,32)),
 ('feed','Забота о Пушке',(1,3,5,8,15,25)),
 ('salvage','Переработка',(1,3,5,10,20,40)),
 ('cook','Готовка',(1,2,4,8,16,32)),
 ('contract','Дневные поручения',(1,3,6,12,21,30)),
 ('wheel','Колесо удачи',(1,3,7,14,21,30)),
 ('draw','Призыв',(1,5,10,25,50,100)),
 ('story','Архив снов',(1,2,4,6,9,12)),
 ('waves','Волны разлома',(1,10,25,50,100,250)),
 ('orders','Заказы',(1,5,15,30,60,100)),
 ('spare','Пощада',(1,3,8,15,30,60)),
 ('multihit','Массовый удар',(1,5,12,25,50,100)),
 ('combo','Комбо',(1,8,20,40,80,150)),
 ('invite','Гости сада',(1,2,3)))

def mark(s,a):
    k=a['kind']
    if k in ('village','bell'):k=a.get('op')
    elif k=='move':k='steps'
    elif k=='order':k='orders'
    else:
        if k not in ('fish','prospect','salvage','cook','contract','wheel'):return
    if k in ('waves','spare','multihit','combo'):return
    if any(key==k for key,_,_ in SERIES):hunt.add(s['hunts'],k)

def list_next(s):
    h=s['hunts'];out=[]
    for key,name,limits in SERIES:
        level=h.get('ranks',{}).get(key,0)
        if level<len(limits):out.append([key,name,level,limits[level]])
    return out

def claim(s,a):
    h=s['hunts']
    row=next((x for x in list_next(s) if x[0]==a.get('key')),None)
    if not row or a.get('rank')!=row[2] or h['stats'].get(row[0],0)<row[3]:raise ValueError()
    key,name,rank,_=row
    h.setdefault('ranks',{})[key]=rank+1
    s['bell']['dust']+=4
    realm.note(s,'deed',name,name+f' · ступень {rank+1} · +4 пыли',dict(rank=rank),dust=4)

def orders(s):
    out=[]
    for n in realm.PEOPLE:
        if n['zone']!=s['region']:continue
        patron=n['id']
        for j in range(4+int(patron<8)):
            code=patron*5+j
            if code in s['village'].get('orders',[]):continue
            kind,qty=(('stock',1+patron%3),('fish',2),('supplies',4),('dust',8),('essence',1))[j]
            out.append(dict(id=code,npc=patron,name=n['name'],x=n['x'],y=n['y'],kind=kind,qty=qty,
                            task=('Починить крышу','Накормить дозор','Снарядить обоз','Зажечь маяк','Вернуть воспоминание')[j]))
            break
    return out

def deliver(s,a):
    order=next((o for o in orders(s) if o['id']==a.get('id')),None)
    if (not order or not s['hp'] or s['hunts']['run'] or s['echo'] or s['embers']['lane'] is not None
        or not realm.near(s,order['x'],order['y'])):raise ValueError()
    key=order['kind'];v=s['village']
    wallet={'stock':s['stock'],'supplies':v,'fish':s['stock'],'dust':s['bell'],'essence':s}[key]
    realm.spend(wallet,s['region'] if key=='stock' else key,order['qty'])
    v.setdefault('orders',[]).append(order['id'])
    npc=str(order['npc'])
    s['ties'][npc]=s['ties'].get(npc,0)+1
    s['xp']+=8;s['coins']+=12
    realm.learn(s,'help')
    realm.note(s,'order',order['name'],order['task']+' · +12 монет, +8 опыта',dict(order=order['id']),trust=1)
