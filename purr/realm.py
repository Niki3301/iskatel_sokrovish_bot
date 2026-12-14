"""Region encounters. Mutations run inside the same transaction as the character."""
import json, secrets, time
from pathlib import Path
WORLD=json.loads(Path(__file__).with_name('ember').joinpath('world.json').read_text())
ZONES=WORLD['zones']
PEOPLE=WORLD['people']
BOSSES=WORLD['bosses']
ENEMIES={b['key']:b for b in BOSSES}
SIDE={b['zone']:b for b in BOSSES[9:]}
SKILLS=('claw','renew','shadow','mystic','tracker','alchemy','artisan','beast','lord','anomaly')
ACTIVE={'errand','prospect','fish','cook','rune','repair','seal','challenge','dodge','technique','dye','retreat'}
CORE={'choice':0,'hunt':0,'sage':1,'city_quest':2,'city_delivery':3,'faction':4}
def init(s):
    for k in ('ties','jobs','stock','lairs','styles','timers','ailments','turns','runes'):
        s.setdefault(k,{})
    s.setdefault('moons',{})
    s.setdefault('echo',None)
    s.setdefault('pact','')
    s.setdefault('safe_pass',False)
    s.setdefault('companion',False)
    s.setdefault('trail','')
    s.setdefault('chronicle',[])
    s.setdefault('explored',[s['region']])
    s.setdefault('dye','russet')
    s.setdefault('wear',0)
    s.setdefault('element','')
    s.setdefault('rivals',[])
    return s

def note(s,kind,who,text,conditions=None,**change):
    story=dict(id=secrets.token_hex(8),time=int(time.time()),region=s['region'],kind=kind,
               actors=[s['public_id'],who],conditions=conditions or {},change=change,text=text)
    s['chronicle']=(s['chronicle']+[story])[-36:]
    s['events'].append(text)

def near(s,x,y):
    return abs(s['x']-x)+abs(s['y']-y)<=1

def spend(s,key,n):
    if s.get(key,0)<n:raise ValueError()
    s[key]-=n

def learn(s,style):
    # Recent actions have more influence. A habit can fade after a change of approach.
    for k,v in list(s['styles'].items()):s['styles'][k]=round(v*.92,3)
    s['styles'][style]=round(s['styles'].get(style,0)+1,3)

def tick(s,key,secs):
    now=time.time()
    if s['timers'].get(key,0)>now:raise ValueError()
    s['timers'][key]=now+secs

def talent(s):
    skills=set(s['skills'])
    if {'mystic','alchemy'}<=skills:return 'Эфирный целитель'
    if {'shadow','tracker'}<=skills:return 'Ночной дозор'
    if {'claw','renew'}<=skills:return 'Стальной коготь'
    return ''

def gear(s):
    return [i for i in s['loot'] if s['equipped_loot'].get(i['slot'])==i['id']]

def use(s,a):
    k=a['kind'];z=s['region'];idx=ZONES.index(z);skills=s['skills']
    if not s['hp']:raise ValueError()
    if k=='errand':
        i=a.get('npc')
        if type(i)!=int or not 5<=i<len(PEOPLE):raise ValueError()
        n=PEOPLE[i];key=str(i);method=a.get('method')
        if n['zone']!=z or not near(s,n['x'],n['y']) or key in s['jobs']:raise ValueError()
        cost=8+idx*2
        if method=='donate':
            spend(s,'coins',cost);s['mercy']+=1;rep=2;text='Вклад в общее дело'
        elif method=='make':
            spend(s['stock'],z,1);s['craft']+=1;rep=3;text='Просьба выполнена своими лапами'
        elif method=='sway' and (s['reputation']>=10 or 'lord' in skills):
            spend(s,'energy',15);rep=1;text='Соседи согласились помочь'
        elif method=='steal':
            s['coins']+=cost;s['shadow']+=1;rep=-3;text='Припасы присвоены'
        else:raise ValueError()
        s['jobs'][key]=method;s['ties'][key]=rep
        s['reputation']+=rep;s['xp']+=10+idx*2
        if rep>0:s['essence']+=1
        if rep>=2:s['inventory'].append('Зелье восстановления')
        learn(s,method)
        note(s,k,n['name'],n['name']+' · '+text,{'method':method,'region':z},reputation=rep,stock=1 if rep>0 else -1)
    elif k=='prospect':
        if not near(s,-6,1):raise ValueError()
        tick(s,z,35);spend(s,'energy',8)
        count=1+int('tracker' in skills or any(i['slot']=='accessory' for i in gear(s)))
        s['stock'][z]=s['stock'].get(z,0)+count;s['xp']+=3
        learn(s,'scout')
        note(s,k,z,WORLD['materials'][idx]+' ×'+str(count),amount=count)
    elif k=='fish':
        if not near(s,0,8):raise ValueError()
        tick(s,'fish',12);spend(s,'energy',6)
        count=2 if secrets.randbelow(5)==0 else 1
        s['stock']['fish']=s['stock'].get('fish',0)+count
        s['events'].append('Улов · серебрянка ×'+str(count));learn(s,'fish')
    elif k=='cook':
        if not near(s,0,0):raise ValueError()
        spend(s['stock'],'fish',1);s['inventory'].append('Зелье восстановления')
        s['craft']+=1;s['events'].append('Уха на костре · получено зелье восстановления')
    elif k=='dye':
        if not near(s,0,0) or a.get('color') not in ('russet','snow','smoke','honey') or a['color']==s['dye']:raise ValueError()
        if a['color']!='russet':spend(s['stock'],z,1)
        s['dye']=a['color']
    elif k=='repair':
        if not near(s,0,0) or not s['wear']:raise ValueError()
        spend(s,'coins',1+s['wear']//3);s['wear']=0;s['events'].append('Снаряжение отремонтировано.')
    elif k=='rune':
        if not near(s,0,0) or a.get('element') not in ('fire','ice','storm') or s['element']==a['element']:raise ValueError()
        spend(s['stock'],z,1);s['element']=a['element'];s['craft']+=1;learn(s,'make')
    elif k=='dodge':
        if s.get('dodge') or s['guard']:raise ValueError()
        spend(s,'energy',12 if 'shadow' in skills else 18);s['dodge']=True;learn(s,'guard')
    elif k=='technique':
        skill=a.get('skill')
        if skill not in skills or skill not in SKILLS or s.get('technique'):raise ValueError()
        spend(s,'energy',15);s['technique']=skill
    elif k=='retreat':
        if near(s,0,0):raise ValueError()
        s.update(x=0,y=0,guard=0,dodge=False,streak=0,technique=None)
        s['events'].append('Ты отступил к костру.')
    elif k in ('seal','challenge'):
        b=SIDE.get(z)
        if not b or not near(s,-5,-5) or b['key'] in s['rivals']:raise ValueError()
        key=b['key'];hp=s['lairs'].get(key,b['hp'])
        if k=='seal':
            if not any(s['ties'].get(str(n['id']),0)>0 for n in PEOPLE if n['zone']==z and n['id']>=5):raise ValueError()
            spend(s['stock'],z,2);s['reputation']+=5
        else:
            turns=s['turns'].get(key,0)+1;s['turns'][key]=turns
            guarded=s['guard'] or s.get('dodge')
            dmg=16+s['weapon_upgrade']*2+min(35,s['xp']//30)+sum(i['bonus'] for i in gear(s) if i['slot']!='armor')
            dmg+=extra_damage(s,key)
            if 'claw' in skills:dmg+=4
            if 'beast' in skills and s['hp']<50:dmg+=8
            hp=max(0,hp-dmg);s['lairs'][key]=hp
            if hp:
                force=8+idx+(5 if hp*2<=b['hp'] else 0)
                if turns%3==0:force*=2
                if guarded:force//=4
                s['hp']=max(0,s['hp']-max(1,force-s['armor_upgrade']))
            s['guard']=0
            if hp:return
            s['daily']['kills']+=1;s['boss_kills']+=1
        s['rivals'].append(key);s['essence']+=4;s['coins']+=20+idx;s['xp']+=50+idx*10
        s['inventory'].append('Печать · '+b['name'])
        note(s,k,b['name'],('Заключён мир' if k=='seal' else 'Победа')+' · '+b['name'],essence=4)

def extra_damage(s,key):
    b=ENEMIES.get(key)
    bonus={'claw':12,'beast':16,'mystic':5,'anomaly':6,'tracker':4}.get(s.get('technique'),0)
    if s['guard'] or s.get('dodge'):bonus+=6 if talent(s)=='Стальной коготь' else 2
    if talent(s)=='Ночной дозор' and s.get('dodge'):bonus+=9
    if b and s['element']==b['weak']:bonus+=14 if key in s['lairs'] or b['id']>=9 else 7
    if 'beast' in s['skills'] and s['hp']<40:bonus+=3
    if s['moons'].get(s['region'])=='keep' and not s['guard'] and not s.get('dodge'):bonus+=2
    if s['pact']=='bell' and s['turns'].get(key,0)%3==2:bonus+=2
    return bonus

def combat(s,a,old):
    k=a['kind'];z=s['region'];passives=set(s['skills'])
    if k not in ('attack','challenge'):return
    key=SIDE[z]['key'] if k=='challenge' else a.get('target') or 'wolf'
    b=ENEMIES.get(key)
    left=s['lairs'].get(key,0) if k=='challenge' else s.get(key,0)
    if k=='attack':s['turns'][key]=s['turns'].get(key,0)+1
    turns=s['turns'][key]
    tech=s.pop('technique',None);dodge=s.pop('dodge',False)
    guarded=old['guard'] or dodge
    damage=max(0,old['hp']-s['hp'])
    if dodge:damage=0
    if guarded and 'renew' in passives:damage=max(0,damage-2)
    if 'artisan' in passives and s['armor']:damage=max(0,damage-1)
    if 'lord' in passives and s['reputation']>=10:damage=max(0,damage-1)
    if b and left and not guarded:
        if left*2<=b['hp']:damage+=2
        if turns%3==0:
            s['ailments'][b['status']]=2
            s['events'].append(b['name']+' · '+b['move'])
    if s['companion'] and left and turns%3==0:
        damage=max(0,damage-4)
        s['events'].append('Дымок прикрыл тебя · до 4 урона поглощено.')
    if s['moons'].get(z)=='free' and guarded:damage=max(0,damage-2)
    if b and s['element']==b['weak']:damage=max(0,damage-3)
    if s['wear']>=20 and not dodge:damage+=2
    if tech in ('renew','shadow','tracker','anomaly'):damage=0
    if tech=='alchemy':s['ailments'].clear()
    if tech=='mystic':s['energy']=min(100,s['energy']+22)
    if tech=='lord':s['guard']=1
    if tech=='artisan':s['wear']=max(0,s['wear']-6)
    if s['ailments'] and 'anomaly' in passives and turns%2==0:s['ailments'].clear()
    for status in list(s['ailments']):
        if not guarded:
            if status in ('poison','bleed','burn'):damage+=1 if 'alchemy' in passives else 3
            if status=='slow':s['energy']=max(0,s['energy']-5)
            if status=='stun':s['streak']=0;s['guard']=0
        s['ailments'][status]-=1
        if s['ailments'][status]<=0:del s['ailments'][status]
    if left:
        if turns%3==0 and 'mystic' in passives:s['energy']=min(100,s['energy']+3)
    else:
        s['ailments'].clear();s['turns'][key]=0
    heal=(9 if tech in ('alchemy','renew') else 0)+(5 if talent(s)=='Эфирный целитель' and tech else 0)
    if damage or heal or dodge or tech or old['hp']>s['hp']:
        s['hp']=max(0,min(100,old['hp']-damage+heal))
    if s['hp']==0:
        s['wear']=min(30,s['wear']+5)
        note(s,'defeat',key,'Поражение · износ снаряжения +5',wear=s['wear'])
    learn(s,'guard' if guarded else 'attack')

def after(s,a,old):
    k=a['kind']
    combat(s,a,old)
    if k=='hunt' and s['hunt']=='done':s['trail']='hide'
    if k in CORE:
        i=CORE[k];n=PEOPLE[i];rep=-2 if a.get('value')=='steal' else 0 if a.get('value')=='leave' else 1
        s['ties'][str(i)]=s['ties'].get(str(i),0)+rep
        note(s,k,n['name'],n['name']+' · '+('доверие выросло' if rep>0 else 'запомнит твой выбор'),{'choice':a.get('value')},trust=rep)
        learn(s,a.get('value') or 'help')
    if k=='move' and s['echo'] and not near(s,6,4):s['echo']=None
    if k in ('retreat','return_home') or not s['hp']:s['echo']=None
    if s['region']!=old['region']:
        s['echo']=None
        s['ailments'].clear();s['streak']=0
        if s['region'] not in s['explored']:
            s['explored'].append(s['region']);learn(s,'scout')
            note(s,'discover',s['region'],'Открыт новый регион · '+str(len(s['explored']))+' из 12',{'from':old['region']})
    if k in ('return_home','retreat'):s['ailments'].clear()
    if k=='replay_boss':
        for b in BOSSES[:8]:
            if b['zone']==s['region']:s['turns'][b['key']]=0

def trail(s,k):
    if s['region']!='cradle' or not s['hp'] or s['embers']['lane'] is not None:raise ValueError()
    if k=='rescue':
        if not near(s,-3,2) or not s['wolf'] or s['companion']:raise ValueError()
        s['inventory'].remove('Лечебная трава')
        injured=s['wolf']<35
        s.update(companion=True,wolf=0,guard=0,dodge=False,streak=0,technique=None)
        s['xp']+=18;s['mercy']+=1 if injured else 2
        learn(s,'help')
        note(s,k,'Дымок','Волк встал на лапы и пошёл за тобой.',{'injured':injured},companion=True,xp=18)
    elif s['hunt']!='active' or not s['companion']:raise ValueError()
    elif k=='scent' and not s['trail'] and s['boar'] and near(s,1,3):
        s['trail']='scent';learn(s,'scout')
        note(s,k,'Дымок','На песке отпечатались копыта. След ведёт к порталу.',trail='scent')
    elif k=='guide' and s['trail']=='scent' and s['boar'] and near(s,5,-3):
        s.update(boar=0,trail='found',guard=0,dodge=False,streak=0,technique=None)
        s['xp']+=18;learn(s,'scout')
        note(s,k,'Дымок','Дымок увёл кабана в чащу. Под корнем лежит сумка.',xp=18,trail='found')
    elif k=='satchel' and s['trail']=='found' and near(s,2,1):
        s.update(trail='returned',hunt='done')
        s['xp']+=30;s['coins']+=12;s['reputation']+=3
        s['ties']['0']=s['ties'].get('0',0)+3
        if not s['armor']:s['armor']='Плащ следопыта'
        else:s['inventory'].append('Плащ следопыта')
        learn(s,'help')
        note(s,k,'Лиска','Сумка возвращена. В подкладке зашит твой старый плащ.',{'quest':s['quest']},xp=30,coins=12,reputation=3,trust=3)
    else:raise ValueError()

def sing(s,a):
    k=a['kind']
    if not s['hp']:raise ValueError()
    if k=='valley_pass':
        if (s['region']!='valley' or s['pact']!='roots' or s.get('valley_reward') or
            not near(s,3,2) or s['valley_beast']!=85):raise ValueError()
        s.update(valley_reward=True,valley_beast=0,safe_pass=True)
        s['xp']+=55;s['reputation']+=3
        learn(s,'scout')
        note(s,k,'Хранитель долины','Корни раздвинулись. Путь в город открыт.',{'pact':'roots'},xp=55,reputation=3)
        return
    if (s['region']!='forest' or s['sage']!='active' or not near(s,6,4) or
        s['boss']!=120 or s['pact'] or s['replay_at'].get('boss')):raise ValueError()
    e=s['echo']
    if k=='echo_start':
        if e:raise ValueError()
        length=4 if s['companion'] else 5
        melody=[secrets.randbelow(3)]
        for _ in range(length-1):melody.append((melody[-1]+1+secrets.randbelow(2))%3)
        s['echo']=dict(id=secrets.token_hex(6),song=melody,step=0,revision=0)
        return
    if not e or a.get('id')!=e['id'] or type(a.get('revision'))!=int or e['revision']!=a['revision']:raise ValueError()
    if k=='echo_exit':
        s['echo']=None
        return
    if k=='echo_play':
        n=a.get('note')
        if type(n)!=int or not 0<=n<3 or e['step']>=len(e['song']):raise ValueError()
        e['step']=e['step']+1 if e['song'][e['step']]==n else 0
        e['revision']+=1
        return
    oath=a.get('oath')
    if k!='echo_pact' or e['step']!=len(e['song']) or oath not in ('roots','bell'):raise ValueError()
    s.update(pact=oath,echo=None,sage='done',boss=0,guard=0,dodge=False,technique=None,streak=0)
    s['amulet']='Корень Ивы' if oath=='roots' else 'Колокольчик памяти'
    s['xp']+=80;s['reputation']+=2;s['ties']['1']=s['ties'].get('1',0)+2
    learn(s,'help' if oath=='roots' else 'scout')
    note(s,k,'Ива','Песня принята. Получен амулет «'+s['amulet']+'».',
         {'companion':s['companion'],'oath':oath},xp=80,reputation=2,trust=2)
