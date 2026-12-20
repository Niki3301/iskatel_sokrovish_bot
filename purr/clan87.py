"""Private camps and consent-based clan headquarters."""
import json
from secrets import token_hex
import re
import contracts87

HOME=(0,0,'Костёр Колыбели')
HQ=(24,22,'Старая кузница · штаб')
MATERIAL='Лечебная трава'
CAP=8
PROJECTS={'shop':(3,'Мастерская','Изготавливай мазь или чай для себя, без платы заказчика.'),
          'ring':(2,'Тренировочная площадка','Открывает тренировку у штаба. На рейтинг не влияет.')}
TROPHIES={'runner':'Сеть Сажевого беглеца','stone':'Осколок дозорного','hunt86':'Крюк из отстойника'}
ROLES={'leader':'Глава','keeper':'Интендант','member':'Участник'}
ACTIONS=tuple('clan87_'+k for k in ('home_build','home_display','create','invite','accept','decline',
     'leave','transfer','role','give','build','make','disband'))

def fail(reason):
    raise ValueError('Клан: '+reason)

def require(s,p):
    if not contracts87.near(s,p):fail('Подойди к отметке: '+p[2]+'.')

def group(c,t):
    return c.execute('''SELECT g.id,g.name,g.stock,g.projects,g.rev,m.role FROM clans87 g
        JOIN clan87_members m ON m.clan=g.id WHERE m.actor=?''',(t,)).fetchone()

def roster(c,gid):
    rows=c.execute('''SELECT m.actor,m.role,p.state FROM clan87_members m JOIN players p ON p.token=m.actor
        WHERE m.clan=? ORDER BY m.joined,m.actor''',(gid,)).fetchall()
    return [(token,role,json.loads(blob)) for token,role,blob in rows]

def public_home(s):
    earned=set(s.get('field86',{}).get('won',[]))|set(s.get('rain_exp77_awards',[]))
    home=s.get('home87',{})
    return dict(built=bool(home),trophy=home.get('trophy'),point=HOME,
                choices={k:label for k,label in TROPHIES.items() if k in earned})

def close_player(s,p):
    return p['region']==s['region'] and abs(p['x']-s['x'])+abs(p['y']-s['y'])<=8

def view(c,t,s,online,now):
    row=group(c,t)
    g=None
    if row:
        gid,name,stock,raw,rev,role=row
        g=dict(id=gid,name=name,stock=stock,rev=rev,role=role,projects=json.loads(raw),
             members=[dict(id=p['public_id'],name=p['name'],role=r,you=actor==t)
                      for actor,r,p in roster(c,gid)])
    invites=[dict(id=id,name=name) for id,name in c.execute('''SELECT g.id,g.name FROM clan87_invites i
            JOIN clans87 g ON i.clan=g.id WHERE i.recipient=? AND i.expires>? ORDER BY i.expires DESC LIMIT 10''',(t,now))]
    nearby=[dict(id=p['id'],name=p['name']) for token,p in online.items()
        if token!=t and close_player(s,p)][:16]
    return dict(home=public_home(s),headquarters=HQ,group=g,invites=invites,nearby=nearby,
                plans=PROJECTS,roles=ROLES,herbs=s['inventory'].count(MATERIAL),
                recipes={key:dict(name=name,materials=mat,ready=contracts87.enough(s,key))
                         for key,(name,mat,_) in contracts87.RECIPES.items()})

def action(c,t,s,a,online,now):
    k=a['kind'].removeprefix('clan87_')
    if k=='home_build':
        require(s,HOME)
        if s.get('home87'):return
        if s['inventory'].count(MATERIAL)<2:fail('Для лагеря нужны две лечебные травы.')
        for _ in range(2):s['inventory'].remove(MATERIAL)
        s['home87']={'trophy':None}
        contracts87.journal(s,'Личный лагерь обустроен.')
        return
    if k=='home_display':
        require(s,HOME)
        h=public_home(s);trophy=a.get('trophy')
        if not h['built'] or (trophy is not None and (not isinstance(trophy,str) or trophy not in h['choices'])):
            fail('В лагере можно выставить только заработанный трофей.')
        s['home87']['trophy']=trophy
        return
    row=group(c,t)
    if k=='create':
        if row:fail('Ты уже в клане.')
        require(s,HQ)
        name=a.get('name')
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-zА-Яа-яЁё0-9][A-Za-zА-Яа-яЁё0-9 -]{1,22}[A-Za-zА-Яа-яЁё0-9]',name):
            fail('Имя клана: 3–24 буквы, цифры, пробелы или дефисы.')
        if c.execute('SELECT 1 FROM clans87 WHERE slug=?',(name.casefold(),)).fetchone():
            fail('Такое имя уже занято.')
        gid=token_hex(8)
        c.execute("INSERT INTO clans87 VALUES (?,?,?,0,'[]',0)",(gid,name,name.casefold()))
        c.execute("INSERT INTO clan87_members VALUES (?,?,'leader',?)",(t,gid,now))
        c.execute('DELETE FROM clan87_invites WHERE recipient=?',(t,))
        return
    if k in ('accept','decline'):
        gid=a.get('clan')
        if not isinstance(gid,str) or not c.execute('SELECT 1 FROM clan87_invites WHERE recipient=? AND clan=? AND expires>?',(t,gid,now)).fetchone():
            fail('Приглашение истекло.')
        if k=='decline':
            c.execute('DELETE FROM clan87_invites WHERE recipient=? AND clan=?',(t,gid))
            return
        if row or not c.execute('SELECT 1 FROM clans87 WHERE id=?',(gid,)).fetchone():
            fail('Клан недоступен или ты уже состоишь в другом.')
        if c.execute('SELECT COUNT(*) FROM clan87_members WHERE clan=?',(gid,)).fetchone()[0]>=CAP:
            fail('Клан уже полон.')
        c.execute("INSERT INTO clan87_members VALUES (?,?,'member',?)",(t,gid,now))
        c.execute('DELETE FROM clan87_invites WHERE recipient=?',(t,))
        c.execute('UPDATE clans87 SET rev=rev+1 WHERE id=?',(gid,))
        return
    if not row:fail('Сначала вступи в клан.')
    gid,_,stock,raw,rev,role=row
    plans=json.loads(raw)
    if a.get('clan')!=gid or type(a.get('rev'))!=int or a['rev']!=rev:
        fail('Штаб обновился. Проверь текущий список и повтори действие.')
    if k in ('invite','transfer','role','disband') and role!='leader':fail('Это доступно только главе.')
    if k=='invite':
        key=next((tok for tok,p in online.items() if p['id']==a.get('id') and close_player(s,p)),None)
        if not key or key==t or group(c,key):fail('Приглашать можно свободного игрока рядом.')
        c.execute('DELETE FROM clan87_invites WHERE expires<=?',(now,))
        c.execute('INSERT INTO clan87_invites VALUES (?,?,?) ON CONFLICT(recipient,clan) DO UPDATE SET expires=excluded.expires',
                  (key,gid,now+86400))
    elif k=='disband':
        if a.get('confirm') is not True or len(roster(c,gid))>1:fail('Расформировать можно только пустой клан с подтверждением.')
        c.execute('DELETE FROM clan87_invites WHERE clan=?',(gid,))
        c.execute('DELETE FROM clan87_members WHERE actor=?',(t,))
        c.execute('DELETE FROM clans87 WHERE id=?',(gid,))
        return
    elif k=='leave':
        if role=='leader':fail('Сначала передай лидерство, либо расформируй пустой клан.')
        c.execute('DELETE FROM clan87_members WHERE actor=?',(t,))
    elif k in ('transfer','role'):
        member=next(((key,r) for key,r,p in roster(c,gid) if key!=t and p['public_id']==a.get('id')),None)
        if not member:fail('Игрок уже не состоит в этом клане.')
        key,previous=member
        if k=='transfer':
            c.execute("UPDATE clan87_members SET role='member' WHERE actor=?",(t,))
            c.execute("UPDATE clan87_members SET role='leader' WHERE actor=?",(key,))
            c.execute('DELETE FROM clan87_invites WHERE clan=?',(gid,))
        else:
            c.execute('UPDATE clan87_members SET role=? WHERE actor=?',('member' if previous=='keeper' else 'keeper',key))
    elif k=='give':
        require(s,HQ)
        if MATERIAL not in s['inventory'] or stock>=60:fail('Нужна трава и свободное место на складе.')
        s['inventory'].remove(MATERIAL)
        stock+=1
    elif k=='build':
        require(s,HQ)
        name=a.get('project')
        if role not in ('leader','keeper') or not isinstance(name,str) or name not in PROJECTS or name in plans:
            fail('Проекты запускают только глава или интендант.')
        cost=PROJECTS[name][0]
        if stock<cost:fail('Не хватает общего запаса.')
        stock-=cost
        plans.append(name)
    elif k=='make':
        require(s,HQ)
        key=a.get('recipe')
        if 'shop' not in plans or not isinstance(key,str) or key not in contracts87.RECIPES or not contracts87.enough(s,key):
            fail('Нужны мастерская и свои материалы.')
        product,mat,_=contracts87.RECIPES[key]
        for name,n in mat.items():
            for _ in range(n):s['inventory'].remove(name)
        s['inventory'].append(product)
        s['craft']+=1
        contracts87.journal(s,'В мастерской изготовлено: '+product)
    else:fail('Действие недоступно.')
    c.execute('UPDATE clans87 SET stock=?,projects=?,rev=rev+1 WHERE id=?',(stock,json.dumps(plans),gid))
