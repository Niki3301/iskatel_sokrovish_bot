"""Evolution tree. All IDs, unlocks, costs and combat bonuses are server-owned."""
import realm
PATHS=(
 ('Хищник','Побеждай диких зверей','claw','Первый удар','по невредимой цели'),
 ('Страж','Блокируй удары стаи','renew','Заслон','при блоке'),
 ('Тень','Уворачивайся или хитри','shadow','Тихий шаг','по оглушённой цели'),
 ('Мистик','Собирай воспоминания и побеждай во снах','mystic','Лунный свет','в разломе и прорыве'),
 ('Следопыт','Исследуй земли и находи следы','tracker','Дальний след','за границей дозора'),
 ('Алхимик','Собирай травы и вари зелья','alchemy','Живица','при здоровье до 50'),
 ('Мастер','Создавай вещи и наноси руны','artisan','Механизм','при атаке вихрем'),
 ('Зверь','Охоться и осваивай третий удар','beast','Рёв','на третьем ударе'),
 ('Повелитель','Помогай жителям и щади зверей','lord','Верность','рядом с Дымком или Пушком'),
 ('Аномалия','Изучай осколки прошлой жизни','anomaly','Разрыв','против вожака'))
PAIRS=((0,1,'Багряный бастион'),(2,4,'Сумеречный дозор'),(3,5,'Звёздный лекарь'),
       (6,7,'Сердце машины'),(8,9,'Венец затмения'))
# Each path is a fork with two independent arms and a capstone.
NEED=((),(0,),(0,),(1,),(2,),(3,),(4,),(5,),(6,),(7,8))
NAMES=('Искра','Натиск','Стойкость','Прилив','Отзвук','Пульс','Сбор','Порыв','Оберег','Пробуждение')
EFFECTS=('Урон +1','Урон +2','Лечение 1','Энергия +2','Урон +3','Лечение 2','Пыль за победу +1','Урон +4','Энергия +3','Урон +5 и лечение 2')

def init(s):
    s['bell'].setdefault('tree',dict(version=1,nodes=[],practice=[0]*10,skin=None))

def progress(s):
    b=s['bell'];h=s.get('hunts',{});stats=h.get('stats',{})
    p=b['tree']['practice']
    scores=[s['power'],int(s['styles'].get('guard',0))+stats.get('block',0),
        s['shadow']+stats.get('dodge',0),len(b['marks'])+b['wins'],len(s['explored'])-1+len(h.get('tracks',[])),
        len(s.get('herbs',[])),s.get('craft',0)*2,s['power']//3+stats.get('combo',0),
        max(0,s['reputation'])+s['mercy_marks'],sum(map(len,s['remnants'].values()))+b['life']-1]
    return [max(p[i],scores[i],3 if path[2] in s.get('skills',[]) else 0) for i,path in enumerate(PATHS)]

def observe(s,k):
    i={'wild_block':1,'wild_dodge':2,'cook':5,'craft':6,'rune':6,'wild_spare':8,'rescue':8,'guide':8}.get(k)
    if i is not None:
        p=s['bell']['tree']['practice'];p[i]=min(999,p[i]+1)

def budget(s):
    return min(30,1+s['xp']//30+2*s['bell']['forms'])

def unlocked(s):
    return [i for i,n in enumerate(progress(s)) if n>=3]

def forms(s):
    nodes=s['bell']['tree']['nodes']
    ranks=[sum(n//10==i for n in nodes) for i in range(10)]
    normal=[i for i,r in enumerate(ranks) if r]
    return normal+[10+j for j,(a,b,_) in enumerate(PAIRS) if min(ranks[a],ranks[b])>=3]

def active(s):
    tree=s['bell']['tree'];ids=forms(s)
    if tree['skin']==-1:return -1
    if tree['skin'] in ids:return tree['skin']
    if not ids:return -1
    if ids[-1]>=10:return ids[-1]
    return max(ids,key=lambda i:sum(n//10==i for n in tree['nodes']))

def command(s,a):
    b=s['bell'];tree=b['tree'];nodes=tree['nodes'];key=a.get('id')
    if a['op']=='reset_tree':
        if not nodes:raise ValueError()
        tree.update(nodes=[],skin=None)
        b['report']='Очки возвращены. Опыт и навыки сохранены.'
        return
    if type(key)!=int:raise ValueError()
    if a['op']=='skin':
        if key!=-1 and key not in forms(s):raise ValueError()
        tree['skin']=key;b['report']='Облик изменён. Таланты действуют независимо от него.'
        return
    i,j=divmod(key,10)
    if (i not in unlocked(s) or key in nodes or len(nodes)>=budget(s)
        or not all(i*10+k in nodes for k in NEED[j])):raise ValueError()
    tree['practice'][i]=max(3,tree['practice'][i])
    nodes.append(key)
    b['report']=PATHS[i][0]+' · '+NAMES[j]
    realm.note(s,'talent',PATHS[i][0],b['report'],dict(node=key))

def bonuses(s):
    nodes=s['bell']['tree']['nodes']
    return [sum(n//10==i for n in nodes) for i in range(10)]

def apply(s,t):
    a=bonuses(s)
    t['crit']=min(70,t['crit']+a[0])
    t['armor']+=a[1]
    t['delay']=max(330,t['delay']-a[2]*8)
    t['power']+=a[3]
    t['find']+=a[4]*3
    t['heal']+=a[5]
    t['mult']+=a[6]*4
    t['health']+=a[7]*5
    t['power']+=a[8] if s['companion'] else a[8]//2
    t['sweep']|=a[9]>=3
    t['power']+=a[9]//2
    hybrids=[n for n in forms(s) if n>=10]
    if 10 in hybrids:t['armor']+=3
    if 11 in hybrids:t['delay']=max(300,t['delay']-40)
    if 12 in hybrids:t['heal']+=3
    if 13 in hybrids:t['mult']+=20
    if 14 in hybrids:t['power']+=5
    t['might']=round(t['power']*(1+t['crit']*(t['mult']-100)/10000)*920/t['delay']*6+
        t['health']*.6+t['armor']*4+t['heal']*3+t['find']*.4)
    t['rate']=12+min(80,t['might']//45)+t['find']//5
    return t

def combat(s,m,k,damage,now):
    if damage<=0:return damage
    b=s['bell'];v=b['stats'];hit=s['wild_hit']
    # Rift has its own force and crit formula. All wild combat uses the same base HP.
    if not m.get('shade'):damage+=v['force']//8
    nodes=b['tree']['nodes']
    if not nodes:return damage
    conditions=(m['hp']==m['max'],k=='wild_block',m.get('stun',0)>now,bool(m.get('shade')),
        max(abs(s['x']),abs(s['y']))>12,s['hp']<=50,k=='wild_sweep',hit.get('combo')==3,
        s['companion'] or s['hunts']['stats'].get('shades',0)>=2 or bool(s['village']['choices']),m.get('elite'))
    effects=[0]*10
    for node in nodes:
        i,j=divmod(node,10)
        if conditions[i]:effects[j]+=1
    add=effects[0]+2*effects[1]+3*effects[4]+4*effects[7]+5*effects[9]
    heal=effects[2]+2*effects[5]+2*effects[9]
    energy=2*effects[3]+3*effects[8]
    if add or heal or energy or effects[6]:
        hit['talent']=min(18,add)
        s['hp']=min(100,s['hp']+min(5,heal))
        s['energy']=min(100,s['energy']+min(6,energy))
        if effects[6]:m['talent_dust']=min(3,effects[6])
    return damage+min(18,add)

def view(s):
    return dict(scores=progress(s),total=budget(s),active=active(s),forms=forms(s))
