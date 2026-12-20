"""Player commissions. All writes happen in one world transaction."""
import json
import re
from collections import Counter
from secrets import token_hex

BOARD=(24,22,'Старая кузница · доска заказов')
DEST={'depot':(33,18,'Сигнальный перрон · Депо'),
      'canals':(49,9,'Лавка Канатницы · Нижние каналы')}
RECIPES={
    'salve':('Походная мазь',{'Лечебная трава':1},'Восстанавливает 35 здоровья. Не тратится при полном здоровье.'),
    'tea':('Чай дозорного',{'Лечебная трава':2},'Восстанавливает 55 энергии. Не тратится при полной энергии.'),
}
APPLY=('job87_create','job87_take','job87_craft','job87_deliver','job87_cancel','job87_release','job87_use','job87_fund')
ACTIVE=('open','taken','sealed')
TTL=2*86400
CAP=3
DAILY_FUND_CAP=3
FUND_VALUE=8
HERB="Лечебная трава"
BAL="craft_tokens87"

def fail(reason):
    raise ValueError('Заказы: '+reason)

def near(s,p):
    return s['region']=='cradle' and s['hp']>0 and abs(s['x']-p[0])+abs(s['y']-p[1])<=1 and not (
        s.get('moon') or s.get('echo') or s.get('rain76',{}).get('run') or s['bell']['battle']
        or s['hunts']['run'] or s['embers']['lane'] is not None)

def journal(s,text):
    s['events']=(s['events']+[text])[-60:]

def enough(s,recipe):
    used=Counter(s['inventory'])
    return all(used[k]>=n for k,n in RECIPES[recipe][1].items())

def use(s,key):
    if not isinstance(key,str) or key not in RECIPES or s['hp']<=0:fail('Нет такого расходника.')
    slot,amount=('hp',35) if key=='salve' else ('energy',55)
    name=RECIPES[key][0]
    if name not in s['inventory'] or s[slot]>=100:fail('Нечего использовать или запас уже полный.')
    s['inventory'].remove(name)
    s[slot]=min(100,s[slot]+amount)
    journal(s,'Использовано: '+name)

def read_player(c,token,migrate):
    row=c.execute('SELECT state FROM players WHERE token=?',(token,)).fetchone()
    if not row:fail('Игрок больше не найден, заказ не изменён.')
    return migrate(json.loads(row[0]))

def save_player(c,token,s):
    c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),token))

def count(c,side,t):
    # side is only an internal literal, never a request parameter.
    return c.execute('SELECT COUNT(*) FROM contracts87 WHERE '+side+"=? AND status IN ('open','taken','sealed')",(t,)).fetchone()[0]

def funded(s,now):
    day=int(now//86400)
    claim=s.get('job_fund87',{})
    return claim.get('count',0) if claim.get('day')==day else 0

def view(c,t,s,now):
    columns="SELECT id,buyer,maker,buyer_name,maker_name,recipe,dest,price,status,rev,due FROM contracts87"
    rows=c.execute(columns+""" WHERE buyer=? OR maker=?
        ORDER BY CASE WHEN status IN ('open','taken','sealed') THEN 0 ELSE 1 END, created DESC,id LIMIT 12""",
        (t,t)).fetchall()+c.execute(columns+""" WHERE status='open' AND buyer<>? AND due>?
        ORDER BY created DESC,id LIMIT 18""",(t,now)).fetchall()
    mine,others=[],[]
    for id,buyer,maker,bn,mn,recipe,dest,price,status,rev,due in rows:
        role='buyer' if buyer==t else 'maker' if maker==t else 'other'
        late=now>=due
        ops=[]
        if role=='buyer' and status in ACTIVE and (late or status!='sealed'):ops.append('cancel')
        if role=='maker' and status in ('taken','sealed'):ops.append('release')
        if not late:
            if role=='other' and status=='open':ops.append('take')
            if role=='maker' and status=='taken':ops.append('craft')
            if role=='maker' and status=='sealed':ops.append('deliver')
        obj=dict(id=id,buyer=bn,maker=mn,recipe=recipe,dest=dest,price=price,status=status,
                 rev=rev,due=due,late=late,role=role,ops=ops)
        (others if role=='other' else mine).append(obj)
    return dict(board=BOARD,places=DEST,balance=s.get(BAL,0),fund_left=DAILY_FUND_CAP-funded(s,now),herbs=s['inventory'].count(HERB),recipes={k:dict(name=name,materials=mat,detail=detail,
                     ready=enough(s,k),owned=s['inventory'].count(name)) for k,(name,mat,detail) in RECIPES.items()},
                mine=sorted(mine,key=lambda j:j['status'] not in ACTIVE)[:12],available=others[:18])

def action(c,t,s,a,now,migrate):
    k=a['kind']
    if k=='job87_use':
        if s.get('rain76',{}).get('run') or s.get('moon') or s.get('echo'):
            fail('Сначала покинь отдельный поединок.')
        use(s,a.get('recipe'))
        return
    if k=='job87_fund':
        if not near(s,BOARD) or HERB not in s['inventory'] or funded(s,now)>=DAILY_FUND_CAP:
            fail('Нужны трава, свободный дневной обмен и доска заказов.')
        n=funded(s,now)+1
        s['inventory'].remove(HERB)
        s[BAL]=s.get(BAL,0)+FUND_VALUE
        s['job_fund87']=dict(day=int(now//86400),count=n)
        journal(s,f'Трава сдана. Получено {FUND_VALUE} жетонов.')
        return
    if k=='job87_create':
        nonce=a.get('nonce')
        if not isinstance(nonce,str) or not re.fullmatch('[a-z0-9]{16,48}',nonce):fail('Не удалось создать номер запроса.')
        if c.execute('SELECT 1 FROM contracts87 WHERE buyer=? AND nonce=?',(t,nonce)).fetchone():return
        recipe,dest,price=a.get('recipe'),a.get('dest'),a.get('price')
        if not isinstance(recipe,str) or recipe not in RECIPES or not isinstance(dest,str) or dest not in DEST:
            fail('Выбери рецепт и место сдачи.')
        if not near(s,BOARD):fail('Подойди к доске у Старой кузницы.')
        if type(price)!=int or not 5<=price<=200 or s.get(BAL,0)<price:fail('Нужно от 5 до 200 ремесленных жетонов и достаточный баланс.')
        if count(c,'buyer',t)>=CAP:fail('Сначала закрой один из трёх активных заказов.')
        s[BAL]=s.get(BAL,0)-price
        c.execute('''INSERT INTO contracts87(id,buyer,maker,buyer_name,maker_name,recipe,dest,price,status,rev,due,created,nonce)
                    VALUES (?,?,NULL,?,NULL,?,?,?,'open',0,?,?,?)''',
                  (token_hex(8),t,s['name'],recipe,dest,price,now+TTL,now,nonce))
        journal(s,f'Заказ открыт. Зарезервировано {price} жетонов.')
        return
    id=a.get('id')
    if not isinstance(id,str) or len(id)!=16 or type(a.get('rev'))!=int:fail('Сначала выбери действующий заказ.')
    row=c.execute('SELECT buyer,maker,recipe,dest,price,status,rev,due,maker_name FROM contracts87 WHERE id=?',(id,)).fetchone()
    if not row or a['rev']!=row[6] or row[5] not in ACTIVE:fail('Этот заказ уже изменился.')
    buyer,maker,recipe,dest,price,status,rev,due,maker_name=row
    late=now>=due
    product,materials,_=RECIPES[recipe]
    if k=='job87_cancel':
        if t!=buyer or status=='sealed' and not late:fail('Отменить готовую посылку можно после окончания срока.')
        if status=='sealed':
            o=read_player(c,maker,migrate)
            o['inventory'].append(product)
            journal(o,'Срок заказа истёк. Изделие возвращено.')
            save_player(c,maker,o)
        changes=('cancelled',maker,maker_name)
        s[BAL]=s.get(BAL,0)+price
        journal(s,f'Заказ отменён. Возвращено {price} жетонов.')
    elif k=='job87_release':
        if t!=maker or status not in ('taken','sealed'):fail('Это не твой заказ.')
        if status=='sealed':s['inventory'].append(product)
        changes=('open',None,None)
        journal(s,'Ты освободил заказ. Готовая вещь возвращена, если была изготовлена.')
    elif late:fail('Срок заказа истёк. Заказчик может вернуть резерв.')
    elif k=='job87_take':
        if status!='open' or buyer==t or not near(s,BOARD):fail('Можно взять только чужой свободный заказ у доски.')
        if count(c,'maker',t)>=CAP:fail('Сначала заверши один из принятых заказов.')
        changes=('taken',t,s['name'])
        journal(s,'Заказ принят: '+product)
    elif k=='job87_craft':
        if t!=maker or status!='taken' or not near(s,BOARD):fail('Изготовить заказ может только мастер у кузницы.')
        if not enough(s,recipe):fail('Не хватает материалов.')
        for name,n in materials.items():
            for _ in range(n):s['inventory'].remove(name)
        s['craft']+=1
        changes=('sealed',t,s['name'])
        journal(s,'Изготовлено и запечатано: '+product)
    elif k=='job87_deliver':
        if t!=maker or status!='sealed' or not near(s,DEST[dest]):fail('Готовую вещь сдаёт мастер в указанном пункте.')
        o=read_player(c,buyer,migrate)
        o['inventory'].append(product)
        journal(o,'Доставлен заказ: '+product)
        save_player(c,buyer,o)
        s[BAL]=s.get(BAL,0)+price
        journal(s,f'Доставлено: {product}. Выплата {price} жетонов.')
        changes=('done',t,s['name'])
    else:fail('Действие недоступно.')
    status2,maker2,name=changes
    c.execute('UPDATE contracts87 SET status=?,maker=?,maker_name=?,rev=rev+1 WHERE id=?',
              (status2,maker2,name,id))
