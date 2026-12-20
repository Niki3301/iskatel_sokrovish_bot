"""One private patrol dispatch over existing terrain and encounters."""
import chapel120
import depot81
import realm

ACTIONS=('patrol140_accept','patrol140_deliver','patrol140_abandon')
ISSUER=(2,1,'Лиска у костра')
CAMP=(0,17,'Соляная заводь')
CHAPEL=(*chapel120.CLUE,'Часовня Безъязыкого колокола')
FOE='scout'
SENTRY=(15,12,'Жестяной дозорный')
HANDOFF=(*depot81.OFFICE,'Зола у Старой кузницы')
WILD=10  # ranges.KINDS index: Крысолов отмели.
AWARD={'coins':8,'xp':10}  # Once per server day, independently of story or PvP.
CHOICES={
    'spare':('Тихий след','Ослабь Крысолова отмели до половины здоровья и отпусти.'),
    'kill':('Защитить груз','Останови Крысолова отмели, чтобы он не напал на груз.'),
}

def state(s):
    return s.setdefault('patrol140',dict(serial=0,active=None,last=None,paid_day=None))

def active(s):
    return s.get('patrol140',{}).get('active')

def near(s,point):
    return realm.near(s,*point[:2])

def available(s):
    return (s['region']=='cradle' and s['hp']>0 and not s.get('echo') and not s.get('moon')
            and not s['hunts']['run'] and not s['bell'].get('battle') and s['embers']['lane'] is None
            and not s['rain76']['run'])

def day(s):
    # The server migration assigns this bucket, not the browser.
    return s['daily']['day']

def fail(text):
    raise ValueError('Дозорный рейс: '+text)

def view(s):
    e=state(s);r=e['active'];route=None
    if r:
        name,where,hint={
            'hunt':('След Крысолова',CAMP,CHOICES[r['choice']][1]),
            'chapel':('К часовне с грузом',CHAPEL,'Пройди мимо плиты у часовни. Открывать печать не обязательно.'),
            'sentry':('Мимо дозора',SENTRY,'Выиграй поединок у дозорного. Старая арка и Северная лестница открыты.'),
            'deliver':('Передать груз Золе',HANDOFF,'Отнеси запечатанный груз Золе у Старой кузницы.'),
        }[r['phase']]
        route=dict(name=name,point=where,hint=hint,near=near(s,where) if s['region']=='cradle' else False,
                   foe=FOE if r['phase']=='sentry' else None)
    return dict(serial=e['serial'],active=dict(r,route=route) if r else None,last=e['last'],
                issuer=ISSUER,near=available(s) and near(s,ISSUER),paid_available=e['paid_day']!=day(s),
                choices=[dict(key=k,label=label,hint=hint) for k,(label,hint) in CHOICES.items()],
                reward=dict(AWARD))

def action(s,a):
    e=state(s);r=e['active'];kind=a['kind']
    if kind=='patrol140_accept':
        choice=a.get('choice')
        if type(a.get('serial')) is not int or a['serial']!=e['serial'] or r:
            fail('Рейс уже изменился.')
        if not available(s) or not near(s,ISSUER):
            fail('Возьми рейс у Лиски в Колыбели.')
        if not isinstance(choice,str) or choice not in CHOICES:
            fail('Выбери, как поступить со зверем.')
        e['serial']+=1
        e['active']=dict(id=e['serial'],rev=0,day=day(s),choice=choice,phase='hunt',
                         eligible=e['paid_day']!=day(s))
        s['events'].append('Лиска поручила дозорный рейс: '+CHOICES[choice][0]+'.')
        return
    key,rev=a.get('id'),a.get('rev')
    if type(key) is not int or type(rev) is not int:
        fail('Нужна актуальная отметка рейса.')
    if kind=='patrol140_deliver' and not r and e['last'] and e['last']['id']==key and e['last']['rev']==rev:
        return  # A repeated network acknowledgment must never issue a second award.
    if not available(s) or not r or r['id']!=key or r['rev']!=rev:
        fail('Рейс уже изменился или действие недоступно.')
    if kind=='patrol140_abandon':
        e['active']=None
        s['events'].append('Дозорный рейс оставлен. Новый можно взять у Лиски.')
        return
    if kind!='patrol140_deliver' or r['phase']!='deliver' or not near(s,HANDOFF):
        fail('Зола ждёт готовый груз у Старой кузницы.')
    # The caller writes these reward balances and the receipt in one transaction.
    paid=r['eligible'] and e['paid_day']!=r['day']
    award=dict(AWARD) if paid else dict(coins=0,xp=0)
    if paid:
        e['paid_day']=r['day']
        for field,value in award.items():s[field]+=value
    text=('Зола: «Сохранил зверю жизнь и довёл груз. Такое запоминают».'
          if r['choice']=='spare' else 'Зола: «Груз цел. Теперь по этой дороге можно вести телеги».')
    report=text+(' · +8 монет, +10 опыта.' if paid else ' · Пробный рейс без выплаты.')
    e.update(active=None,last=dict(id=key,rev=rev,choice=r['choice'],day=r['day'],paid=paid,
                                   reward=award,report=text))
    realm.note(s,'patrol140','Зола',report,dict(dispatch=key,choice=r['choice'],paid=paid),**award)

def advance(s,r,phase,text):
    r.update(phase=phase,rev=r['rev']+1)
    s['events'].append(text)

def on_hunt(s,m,way):
    r=active(s)
    if (r and r['phase']=='hunt' and available(s) and m.get('species')==WILD
        and not m.get('opener') and not m.get('shade') and way==r['choice']
        and abs(m['x']-CAMP[0])+abs(m['y']-CAMP[1])<=7):
        r['animal']=m['id']
        advance(s,r,'chapel','Крысолов больше не угрожает грузу. Иди к часовне.')

def on_walk(s):
    r=active(s)
    if r and r['phase']=='chapel' and available(s) and near(s,CHAPEL):
        advance(s,r,'sentry','Плита часовни позади. Дорогу к Золе держит Жестяной дозорный.')

def on_match_start(s,match):
    r=active(s)
    if r and r['phase']=='sentry' and match['foe']==FOE:
        match['dispatch140']=r['id']

def on_match_win(s,match):
    r=active(s)
    if r and r['phase']=='sentry' and match['foe']==FOE and match.get('dispatch140')==r['id']:
        r['bout']=match['id']
        advance(s,r,'deliver','Дозор пройден. Отнеси запечатанный груз Золе.')
