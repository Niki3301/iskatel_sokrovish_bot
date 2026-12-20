import arch_weapon
import siege,frontier,ranges,continent,wayfarers
import patrol140
import forgepath, fellowship, dojo, arena, raincity, rain_expedition, rain_gear, depot81, dam82, chapel120
import cycles, watchfire, fireflies, hunt, hearth, banners, deeds, depths, witness, instinct
import wild, billing, night, terrain, field86
import exchange, caravan, contracts87, clan87, team88, replay89, trials89, spectate89
import moon
import hmac, re, storage, realm
from build import LEGACY, ATLAS, atlas_bytes, yandex, ember_pack, promo_pack, ASSETS
import json, os, secrets, time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parent
import gzip
from functools import lru_cache
STATIC={**LEGACY,**ASSETS,'ui.css':'text/css; charset=utf-8',**dict.fromkeys(('client.js','engine.js','pack.js','ui.js'),'text/javascript; charset=utf-8')}
@lru_cache(maxsize=96)
def static_bytes(name,tag,zipped):
    body=atlas_bytes(name) if name in ATLAS else (ROOT/name).read_bytes()
    return gzip.compress(body,compresslevel=3,mtime=0) if zipped else body

DB=Path(os.environ.get('PURR_DB_PATH',str(ROOT/'world.db')))
lock=Lock()
hits={}
presence={}
chat=[]
duels={}
duel_invites={}
def duel_view(t):
    d=duels.get(t)
    if d and d['expires']<time.time():
        for k in d['hp']:duels.pop(k,None)
        d=None
    return dict(active=dict(hp=d['hp'][t],enemy_hp=d['hp'][next(k for k in d['hp'] if k!=t)]) if d else None,invites=[dict(id=presence[k][1]['id'],name=presence[k][1]['name']) for k,e in duel_invites.get(t,{}).items() if k in presence and e>time.time()])
RAID_HP=500
raid=dict(hp=RAID_HP,round=1,ready=0,contributors={},turn=0)
def raid_warning(turn):
    return turn%3==2
def raid_view():
    if raid['hp']==0 and time.time()>=raid['ready']:
        raid.update(hp=RAID_HP,round=raid['round']+1,ready=0,contributors={},turn=0)
    return dict(turn=raid['turn'],warning=raid_warning(raid['turn']),hp=raid['hp'],max_hp=RAID_HP,round=raid['round'],participants=len(raid['contributors']),ready=raid['ready'])
def public_player(t,s):
    return dict(id=s['public_id'],name=s['name'],form=cycles.lineage.active(s),x=s['x']+s.get('sx',0)/1000,y=s['y']+s.get('sy',0)/1000,region=s['region'],level=1+s['xp']//30,hp=s['hp'])
def touch(t,s):
    with lock:
        now=time.monotonic()
        for key in list(presence):
            if now-presence[key][0]>20:del presence[key]
        presence[t]=(now,public_player(t,s))
def active_players():
    with lock:
        now=time.monotonic()
        return {key:p for key,(stamp,p) in presence.items() if now-stamp<=20}
def db():
    return storage.database(DB)
def fresh():
    return dict(x=0,y=0,hp=100,coins=0,mercy=0,shadow=0,power=0,quest='new',wolf=35,inventory=[],events=['Ты переродился в Зелёной колыбели.'])
WEAPONS=[f'{material} · {form}' for material in ('Кость','Дерево','Сталь','Лунный камень','Обсидиан','Мифрил','Эфир','Звёздный сплав') for form in ('Коготь','Клинок','Копьё','Молот','Лук','Посох','Серп')]
ARMORS=[f'{material} · {form}' for material in ('Кожа','Кость','Сталь','Лунная ткань','Обсидиан','Мифрил','Эфир','Звёздный сплав') for form in ('Панцирь','Мантия','Кираса','Плащ','Доспех','Жилет','Кольчуга')]+['Доспех прародителя','Облачение вечности']
ACCESSORIES=[f'{form} · {aspect}' for form in ('Кольцо','Амулет','Талисман','Браслет','Печать','Кулон','Диадема','Руна','Медальон','Оберег','Кристалл','Брошь','Цепь','Перстень','Сфера','Реликвия','Корона') for aspect in ('Лес','Луна','Солнце','Пламя','Лёд','Тень','Свет','Глубины','Ветер','Земля','Эфир')]
REPLAY={'forest':('boss',120,'sage'),'ash':('ash_boss',160,'ash_reward'),'ice':('ice_boss',210,'ice_reward'),'ruins':('ruins_boss',260,'ruins_reward'),'under':('under_boss',320,'under_reward'),'forbidden':('forbidden_boss',380,'forbidden_reward'),'ancient':('ancient_boss',450,'ancient_reward'),'ascended':('ascended_boss',600,'ascended_reward')}
storage.catalog={'weapon':WEAPONS,'armor':ARMORS,'accessory':ACCESSORIES}
def migrate(s,water_rev=None):
    s.setdefault('embers',{'won':False,'best':0,'step':0,'lane':None,'chain':0,'peak':0})
    s.setdefault('streak',0)
    s.setdefault('replay_at',{});s.setdefault('boss_kills',0);s.setdefault('essence',0);s.setdefault('ascension',0);s.setdefault('daily',{'day':-1,'kills':0,'claimed':False})
    s.setdefault('rating',1000);s.setdefault('wins',0);s.setdefault('losses',0)
    if 'public_id' not in s:s['public_id']=secrets.token_hex(8)
    s.setdefault('name','Странник '+s['public_id'][:4])
    s.setdefault('ascended_boss',600);s.setdefault('ascended_reward',False);s.setdefault('ascended_turn',0)
    s.setdefault('ancient_boss',450);s.setdefault('ancient_reward',False);s.setdefault('ancient_turn',0)
    s.setdefault('faction',None);s.setdefault('reputation',0);s.setdefault('exile_quest',False);s.setdefault('forbidden_reward',False);s.setdefault('forbidden_boss',380)
    s.setdefault('loot',[]);s.setdefault('equipped_loot',{})
    s.setdefault('under_boss',320);s.setdefault('under_reward',False);s.setdefault('under_turn',0)
    s.setdefault('ruins_boss',260);s.setdefault('ruins_reward',False);s.setdefault('ruins_turn',0)
    s.setdefault('ice_boss',210);s.setdefault('ice_reward',False);s.setdefault('ice_turn',0)
    s.setdefault('ash_boss',160);s.setdefault('ash_reward',False);s.setdefault('ash_turn',0)
    s.setdefault('ash_guardian',150);s.setdefault('ash_mark',False)
    s.setdefault('city_quest','new')
    s.setdefault('weapon_upgrade',0);s.setdefault('armor_upgrade',0);s.setdefault('accessory',None)
    s.setdefault('valley_beast',85);s.setdefault('valley_reward',False)
    s.setdefault('boss',120);s.setdefault('boss_turn',0);s.setdefault('sage','new');s.setdefault('amulet',None)
    s.setdefault('boar',60);s.setdefault('hunt','new');s.setdefault('armor',None);s.setdefault('region','cradle');s.setdefault('forest_wolf',50)
    s.setdefault('xp',0);s.setdefault('weapon',None);s.setdefault('guard',0);s.setdefault('herbs',[]);s.setdefault('craft',0);s.setdefault('skills',[]);s.setdefault('energy',100)
    if s['daily']['day']!=int(time.time()//86400):
        s['daily']={'day':int(time.time()//86400),'kills':0,'claimed':False}
    siege.init(s)
    witness.init(s)
    frontier.init(s)
    raincity.init(s)
    patrol140.state(s)
    rain_gear.state(s)
    depot81.state(s)
    dam82.state(s)
    continent.reveal(s)
    return hearth.init(hunt.init(fireflies.init(terrain.relocate(cycles.init(wild.init(realm.init(s))),water_rev is None or bool(water_rev)))))
def act(s,a,conn=None):
    water_rev=dam82.revision(conn) if s.get('region')=='cradle' and s['x']>=dam82.X-1 else None
    migrate(s,water_rev)
    s.setdefault('xp',0);s.setdefault('weapon',None);s.setdefault('guard',0);s.setdefault('herbs',[]);s.setdefault('craft',0)
    cycles.accrue(s)
    old={key:s[key] for key in ('hp','region','guard')}
    old.update(x=s['x'],y=s['y'],dodge=s.get('dodge'))
    old['technique']=s.get('technique')
    resolved=s['daily']['resolve']
    waves_before=s['hunts']['stats'].get('waves',0)
    k=a.get('kind'); x,y=s['x'],s['y']
    bonuses={i['slot']:i['bonus'] for i in s['loot'] if s['equipped_loot'].get(i['slot'])==i['id']}
    sets={}
    for i in s['loot']:
        if i.get('set') and not i.get('tactical78') and s['equipped_loot'].get(i['slot'])==i['id']:sets[i['set']]=sets.get(i['set'],0)+1
    if any(n>=2 for n in sets.values()):bonuses['weapon']=bonuses.get('weapon',0)+4
    if any(n>=3 for n in sets.values()):bonuses['armor']=bonuses.get('armor',0)+5
    if k=='attack':
        key=a.get('target') or 'wolf'
        bonuses['weapon']=bonuses.get('weapon',0)+realm.extra_damage(s,key)
    if s.get('dodge') and isinstance(k,str) and k.endswith('guard'):raise ValueError()
    before={e:s.get(e,0) for e in ('wolf','boar','forest_wolf','valley_beast','boss','ash_guardian','ash_boss','ice_boss','ruins_boss','under_boss','forbidden_boss','ancient_boss','ascended_boss')}
    if k in ('moon_start','moon_turn'):moon.run(s,a)
    elif s.get('moon'):raise ValueError()
    elif k in raincity.ACTIONS:raincity.action(s,a,conn)
    elif s['rain76']['run'] and k not in ('prowl',):raise ValueError('Город: сначала закончи или покинь бой.')
    elif k in patrol140.ACTIONS:patrol140.action(s,a)
    elif k in field86.ACTIONS:field86.action(s,a)
    elif k=='bell':
        cycles.run(s,a,storage.catalog,conn)
    elif k=='banner' and conn is not None:banners.run(conn,s,a)
    elif k=='order':deeds.deliver(s,a)
    elif k=='deed':deeds.claim(s,a)
    elif k=='depth_event':depths.decide(s,a)
    elif k=='depth_guardian':depths.fight_guardian(s,a,bonuses.get('weapon',0))
    elif k=='depth':depths.move(s,a)
    elif k=='journey':wayfarers.visit(s,a)
    elif k=='reinforce':siege.reinforce(s,a)
    elif k=='village':hearth.run(s,a)
    elif k=='witness':witness.act(s,a)
    elif k in ('hunt_start','hunt_stop','hunt_reward','hunt_pick'):
        paths=wild.pursuit(s['region'],(x,y)) if k in ('hunt_start','hunt_pick') and not wild.safe(s['region'],x,y) else None
        hunt.command(s,a,paths)
    elif k in ('wheel','lantern_claim'):fireflies.run(s,a)
    elif k in wild.ACTIONS:wild.run(s,a,bonuses)
    elif k in realm.ACTIVE:realm.use(s,a)
    elif k in ('ember_start','ember_hit','ember_stop'):
        e=s['embers']
        if s['region']!='cradle' or abs(x)+abs(y)>1 or not s['hp']:raise ValueError()
        now=time.time()
        if k=='ember_start':
            if e['lane'] is not None:raise ValueError()
            e.update(lane=secrets.randbelow(6),step=0,chain=0,peak=0,at=now,run=secrets.token_hex(5))
        elif k=='ember_stop':
            e.update(lane=None,step=0)
        else:
            lane=e['lane']
            if lane is None or a.get('run')!=e['run'] or a.get('step')!=e['step'] or type(a.get('lane'))!=int or a['lane']!=lane:raise ValueError()
            e['chain']=e['chain']+1 if now-e['at']<=2.4 else 1
            e['peak']=max(e['peak'],e['chain'])
            e['step']+=1
            e['at']=now
            if e['step']==8:
                e.update(lane=None,best=max(e['best'],e['peak']))
                if not e['won']:
                    e['won']=True
                    s['coins']+=12
                    s['xp']+=15
                    s['events'].append('Костёр спасён! +12 монет и +15 опыта.')
                else:s['events'].append('Костёр спасён. Лучшая серия за раунд — '+str(e['peak'])+' из 8.')
            else:e['lane']=(lane+1+secrets.randbelow(5))%6
    elif k in ('echo_start','echo_play','echo_pact','echo_exit','valley_pass'):
        realm.sing(s,a)
    elif k=='replay_boss':
        entry=REPLAY.get(s['region'])
        if not entry or abs(x)+abs(y)>1:raise ValueError()
        enemy,hp,flag=entry
        if s.get(enemy)!=0 or (s.get(flag)!='done' if flag=='sage' else not s.get(flag)) or time.time()-s['replay_at'].get(enemy,0)<120:raise ValueError()
        s[enemy]=hp;s['boss_turn' if enemy=='boss' else s['region']+'_turn']=0
        if enemy=='boss':s['sage']='active';s['boss_turn']=0
        s['guard']=0;s['replay_at'][enemy]=time.time()
    elif k=='daily_claim':
        if s['daily']['kills']<3 or s['daily']['claimed']:raise ValueError()
        s['daily']['claimed']=True;s['coins']+=50;s['essence']+=3
    elif k=='salvage':
        item=next((i for i in s['loot'] if i['id']==a.get('id')),None)
        if not item or item.get('crafted') or item['id'] in s['equipped_loot'].values():raise ValueError()
        s['loot'].remove(item);s['essence']+=max(1,item['bonus']//2)
    elif k=='ascend':
        if not s['ascended_reward'] or s['essence']<20*(s['ascension']+1) or s['ascension']>=5 or abs(x)+abs(y)>1:raise ValueError()
        s['essence']-=20*(s['ascension']+1);s['ascension']+=1;s['xp']+=150
    elif k=='rename':
        name=a.get('name')
        if not isinstance(name,str) or not 2<=len(name.strip())<=20 or not all(c.isalnum() or c in ' _-' for c in name):raise ValueError()
        s['name']=name.strip()
    elif k=='ancient_travel' and s['region']=='forbidden' and s['forbidden_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='ancient';s['x']=-8;s['y']=0
    elif k=='travel' and s['region']=='ancient' and abs(x+8)+abs(y)<=1:
        s['region']='forbidden';s['x']=8;s['y']=0
    elif k=='ancient_guard' and s['region']=='ancient' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['ancient_boss']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='ancient_boss' and s['region']=='ancient' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['ancient_boss']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(8 if s['ancient_reward'] else 0)
        s['ancient_boss']=max(0,s['ancient_boss']-damage);s['ancient_turn']+=1
        if s['ancient_boss']:
            incoming=36*(2 if s['ancient_turn']%3==0 else 1)
            if s['guard']:incoming//=4
            s['hp']=max(0,s['hp']-max(1,incoming-bonuses.get('armor',0)-s['armor_upgrade']))
        else:
            s['ancient_reward']=True;s['xp']+=400;s['coins']+=200;s['inventory'].append('Корона древних')
        s['guard']=0
    elif k=='ascended_travel' and s['region']=='ancient' and s['ancient_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='ascended';s['x']=-8;s['y']=0
    elif k=='travel' and s['region']=='ascended' and abs(x+8)+abs(y)<=1:
        s['region']='ancient';s['x']=8;s['y']=0
    elif k=='ascended_guard' and s['region']=='ascended' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['ascended_boss']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='ascended_boss' and s['region']=='ascended' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['ascended_boss']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(8 if s['ancient_reward'] else 0)
        s['ascended_boss']=max(0,s['ascended_boss']-damage);s['ascended_turn']+=1
        if s['ascended_boss']:
            incoming=44*(2 if s['ascended_turn']%3==0 else 1)
            if s['guard']:incoming//=4
            s['hp']=max(0,s['hp']-max(1,incoming-bonuses.get('armor',0)-s['armor_upgrade']))
        else:
            s['ascended_reward']=True;s['xp']+=600;s['coins']+=300;s['inventory'].append('Искра вознесения')
        s['guard']=0
    elif k=='exile_travel' and s['region']=='under' and s['under_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='exile';s['x']=-8;s['y']=0
    elif k=='travel' and s['region']=='exile' and abs(x+8)+abs(y)<=1:
        s['region']='under';s['x']=8;s['y']=0
    elif k=='faction' and s['region']=='exile' and abs(x-2)+abs(y-1)<=1 and not s['faction']:
        if a.get('value') not in ('wardens','wanderers'):raise ValueError()
        s['faction']=a['value'];s['reputation']=10;s['exile_quest']=True;s['xp']+=60
        if s['faction']=='wardens':s['mercy']+=3
        else:s['shadow']+=3;s['coins']+=30
        s['events'].append('Выбран союз. Запретная территория открыта.')
    elif k=='forbidden_travel' and s['region']=='exile' and s['exile_quest'] and abs(x-8)+abs(y)<=1:
        s['region']='forbidden';s['x']=-8;s['y']=0
    elif k=='travel' and s['region']=='forbidden' and abs(x+8)+abs(y)<=1:
        s['region']='exile';s['x']=8;s['y']=0
    elif k=='forbidden_guard' and s['region']=='forbidden' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['forbidden_boss']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='forbidden_boss' and s['region']=='forbidden' and abs(x-5)+abs(y-3)<=1 and s['hp']>0 and s['forbidden_boss']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(5 if s['faction']=='wanderers' else 0)
        s['forbidden_boss']=max(0,s['forbidden_boss']-damage)
        if s['forbidden_boss']:s['hp']=max(0,s['hp']-max(1,(8 if s['guard'] else 32)-bonuses.get('armor',0)-s['armor_upgrade']-(4 if s['faction']=='wardens' else 0)))
        else:s['forbidden_reward']=True;s['xp']+=320;s['coins']+=150;s['reputation']+=25;s['inventory'].append('Печать запретных земель')
        s['guard']=0
    elif k=='equip_loot':
        item=next((i for i in s['loot'] if i['id']==a.get('id')),None)
        if not item:raise ValueError()
        s['equipped_loot'][item['slot']]=item['id']
    elif k=='sell_loot' and s['region']=='city' and abs(x-2)+abs(y-1)<=1:
        item=next((i for i in s['loot'] if i['id']==a.get('id')),None)
        if not item or item.get('crafted') or item['id'] in s['equipped_loot'].values():raise ValueError()
        s['loot'].remove(item);s['coins']+=item['value']
    elif k in ('rescue','scent','guide','satchel'):
        realm.trail(s,k)
    elif k=='patrol' and s['region'] in ('cradle','forest','valley') and abs(x)+abs(y)<=1 and s['hp']>0:
        enemies={'cradle':('wolf','boar'),'forest':('forest_wolf',),'valley':('valley_beast',)}[s['region']]
        if any(s[e]>0 for e in enemies):raise ValueError()
        if time.time()<s.get('patrol_ready',0):raise ValueError()
        for e in enemies:
            if e=='wolf' and s.get('companion'):continue
            s[e]={'wolf':35,'boar':60,'forest_wolf':50,'valley_beast':85}[e]
        s['patrol_ready']=time.time()+60;s['events'].append('Новая охота началась.')
    elif k=='artifact' and s['energy']>=25 and a.get('item') in ('Жемчужина глубин','Сердце обсидиана') and a['item'] in s['inventory'] and s['hp']>0:
        if a['item']=='Жемчужина глубин' and s['hp']<100:s['hp']=min(100,s['hp']+45)
        elif a['item']=='Сердце обсидиана' and not s['guard']:s['guard']=1
        else:raise ValueError()
        s['energy']-=25
    elif k=='ruins_travel' and s['region']=='ice' and s['ice_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='ruins';s['x']=-8;s['y']=0;s['events'].append('Затонувшие руины')
    elif k=='travel' and s['region']=='ruins' and abs(x+8)+abs(y)<=1:
        s['region']='ice';s['x']=8;s['y']=0
    elif k=='ruins_guard' and s['region']=='ruins' and abs(x-5)+abs(y-3)<=1 and s['ruins_boss']>0 and s['hp']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='ruins_boss' and s['region']=='ruins' and abs(x-5)+abs(y-3)<=1 and s['ruins_boss']>0 and s['hp']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(4 if 'claw' in s['skills'] else 0)+(3 if 'lord' in s['skills'] else 0)+(2 if s['accessory'] else 0)
        s['ruins_boss']=max(0,s['ruins_boss']-damage);s['ruins_turn']+=1;s['power']+=1
        if s['ruins_boss']:
            incoming=24*(2 if s['ruins_turn']%3==0 else 1)
            if s['guard']:incoming//=4
            s['hp']=max(0,s['hp']-max(1,incoming-(5+s['armor_upgrade']+bonuses.get('armor',0) if s['armor'] else 0)))
        else:
            s['ruins_reward']=True;s['weapon']='Коготь глубин';s['xp']+=210;s['coins']+=100;s['inventory'].append('Жемчужина глубин')
        s['guard']=0
    elif k=='under_travel' and s['region']=='ruins' and s['ruins_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='under';s['x']=-8;s['y']=0;s['events'].append('Подземное королевство')
    elif k=='travel' and s['region']=='under' and abs(x+8)+abs(y)<=1:
        s['region']='ruins';s['x']=8;s['y']=0
    elif k=='under_guard' and s['region']=='under' and abs(x-5)+abs(y-3)<=1 and s['under_boss']>0 and s['hp']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='under_boss' and s['region']=='under' and abs(x-5)+abs(y-3)<=1 and s['under_boss']>0 and s['hp']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(4 if 'claw' in s['skills'] else 0)+(3 if 'lord' in s['skills'] else 0)+(2 if s['accessory'] else 0)
        s['under_boss']=max(0,s['under_boss']-damage);s['under_turn']+=1;s['power']+=1
        if s['under_boss']:
            incoming=28*(2 if s['under_turn']%3==0 else 1)
            if s['guard']:incoming//=4
            s['hp']=max(0,s['hp']-max(1,incoming-(5+s['armor_upgrade']+bonuses.get('armor',0) if s['armor'] else 0)))
        else:
            s['under_reward']=True;s['weapon']='Обсидиановый коготь';s['xp']+=260;s['coins']+=125;s['inventory'].append('Сердце обсидиана')
        s['guard']=0
    elif (s['region']=='ash' and s['ash_mark'] and s['ash_boss']>0 and s['hp']>0
          and abs(x-5)+abs(y-3)<=1 and (k=='ash_boss_guard' or (k=='attack' and a.get('target')=='ash_boss'))):
        if k=='ash_boss_guard':
            s['guard']=1
        else:
            damage=30+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)
            s['ash_boss']=max(0,s['ash_boss']-damage)
            s['ash_turn']+=1
            if s['ash_boss']:
                incoming=36 if s['ash_turn']%3==0 else 18
                if s['guard']:incoming//=4
                s['hp']=max(0,s['hp']-max(1,incoming-bonuses.get('armor',0)-s['armor_upgrade']))
            else:
                s.update(ash_reward=True,xp=s['xp']+140,coins=s['coins']+70)
                s['events'].append('Пепельный владыка повержен. Ледяной портал открыт на востоке.')
            s['guard']=0
    elif k=='ice_travel' and s['region']=='ash' and s['ash_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='ice';s['x']=-8;s['y']=0
    elif k=='travel' and s['region']=='ice' and abs(x+8)+abs(y)<=1:
        s['region']='ash';s['x']=8;s['y']=0
    elif k=='ice_guard' and s['region']=='ice' and abs(x-5)+abs(y-3)<=1 and s['ice_boss']>0 and s['hp']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='ice_boss' and s['region']=='ice' and abs(x-5)+abs(y-3)<=1 and s['ice_boss']>0 and s['hp']>0:
        damage=(48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(4 if 'claw' in s['skills'] else 0)+(3 if 'lord' in s['skills'] else 0)+(2 if s['accessory'] else 0)
        s['ice_boss']=max(0,s['ice_boss']-damage);s['ice_turn']+=1;s['power']+=1
        if s['ice_boss']:
            incoming=42 if s['ice_turn']%3==0 else 20
            if s['guard']:incoming//=4
            s['hp']=max(0,s['hp']-max(1,incoming-(5+s['armor_upgrade']+bonuses.get('armor',0) if s['armor'] else 0)))
        else:
            s['ice_reward']=True;s['weapon']='Морозный коготь';s['xp']+=170;s['coins']+=85;s['events'].append('Ледяной хранитель побеждён. Стихии объединены.')
        s['guard']=0
    elif k=='ash_travel' and s['region']=='city' and s['city_quest']=='done' and abs(x-8)+abs(y)<=1:
        s['region']='ash';s['x']=-8;s['y']=0;s['events'].append('Ты вошёл в Пепельные пустоши.')
    elif k=='travel' and s['region']=='ash' and abs(x+8)+abs(y)<=1:
        s['region']='city';s['x']=8;s['y']=0
    elif k=='attack' and a.get('target')=='ash_guardian' and s['region']=='ash' and abs(x-4)+abs(y-2)<=1 and s['ash_guardian']>0 and s['hp']>0:
        damage=(30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(4 if 'claw' in s['skills'] else 0)+(3 if 'lord' in s['skills'] else 0)+(2 if s['accessory'] else 0)
        s['ash_guardian']=max(0,s['ash_guardian']-damage);s['power']+=1
        if s['ash_guardian']:s['hp']=max(0,s['hp']-max(1,(6 if s['guard'] else 22)-s['armor_upgrade']-(3 if s['armor'] else 0)))
        else:s['xp']+=120;s['coins']+=60;s['weapon']='Пламенный коготь';s['ash_mark']=True;s['events'].append('Пепельный страж побеждён. Получена огненная метка.')
        s['guard']=0
    elif k=='ash_guard' and s['region']=='ash' and abs(x-4)+abs(y-2)<=1 and s['ash_guardian']>0 and s['hp']>0:s['guard']=1
    elif k=='city_travel' and s['region']=='valley' and s['valley_reward'] and abs(x-8)+abs(y)<=1:
        s['region']='city';s['x']=-8;s['y']=0;s['events'].append('Ты вошёл в Город тысячи крыш.')
    elif k=='travel' and s['region']=='city' and abs(x+8)+abs(y)<=1:
        s['region']='valley';s['x']=8;s['y']=0
    elif k=='city_quest' and s['region']=='city' and abs(x-2)+abs(y-1)<=1:
        if s['city_quest']=='new':s['city_quest']='active';s['events'].append('Торговец Марс просит передать письмо кузнецу.')
        else:raise ValueError()
    elif k=='city_delivery' and s['region']=='city' and abs(x+3)+abs(y-2)<=1 and s['city_quest']=='active':
        s['city_quest']='done';s['coins']+=20;s['xp']+=25;s['events'].append('Письмо доставлено кузнецу Грому.')
    elif k=='city_buy' and s['region']=='city' and abs(x-2)+abs(y-1)<=1 and s['coins']>=12:
        s['coins']-=12;s['inventory'].append('Зелье восстановления')
    elif k=='upgrade' and (abs(x)+abs(y)<=1 or (s['region']=='city' and abs(x+3)+abs(y-2)<=1)):
        slot=a.get('slot')
        if slot not in ('weapon','armor') or not s[slot]:raise ValueError()
        key=slot+'_upgrade';cost=10*(s[key]+1)
        if s[key]>=5 or s['coins']<cost:raise ValueError()
        s['coins']-=cost;s[key]+=1;s['craft']+=1;s['events'].append('Экипировка улучшена до +'+str(s[key]))
    elif k=='ring' and abs(x)+abs(y)<=1 and not s['accessory'] and s['coins']>=15 and 'artisan' in s['skills']:
        s['coins']-=15;s['accessory']='Кольцо ремесленника';s['craft']+=1
    elif k=='rage' and 'beast' in s['skills'] and s['energy']>=30 and 0<s['hp']<=50:
        s['energy']-=30;s['hp']=min(100,s['hp']+35);s['guard']=1
    elif k=='command' and 'lord' in s['skills'] and s['energy']>=25 and not s['guard']:
        s['energy']-=25;s['guard']=1
    elif k=='anomaly' and 'anomaly' in s['skills'] and s['energy']>=40 and s['hp']<100:
        s['energy']-=40;s['hp']=100
    elif k=='brew' and 'alchemy' in s['skills'] and abs(x)+abs(y)<=1 and s['inventory'].count('Лечебная трава')>=2:
        for _ in range(2):s['inventory'].remove('Лечебная трава')
        s['inventory'].append('Зелье восстановления');s['xp']+=5
    elif k=='potion' and 'Зелье восстановления' in s['inventory'] and (s['hp']<100 or s['energy']<100):
        s['inventory'].remove('Зелье восстановления');s['hp']=min(100,s['hp']+65);s['energy']=min(100,s['energy']+30)
    elif k=='meditate' and 'mystic' in s['skills'] and abs(x)+abs(y)<=1 and s['energy']<100:
        s['energy']=100
    elif k=='track' and 'tracker' in s['skills'] and s['energy']>=15 and s['hp']>0 and not s['guard']:
        s['energy']-=15;s['guard']=1
    elif k=='valley_travel' and s['region']=='forest' and abs(x-8)+abs(y)<=1 and s['sage']=='done':
        s['region']='valley';s['x']=-8;s['y']=0;s['events'].append('Ты вошёл в Долину забытых когтей.')
    elif k=='travel' and s['region']=='valley' and abs(x+8)+abs(y)<=1:
        s['region']='forest';s['x']=8;s['y']=0
    elif k=='attack' and a.get('target')=='valley_beast' and s['region']=='valley' and abs(x-3)+abs(y-2)<=1 and s['valley_beast']>0 and s['hp']>0:
        damage=(30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+(4 if 'claw' in s['skills'] else 0)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(2 if s['accessory'] else 0)+(5 if 'beast' in s['skills'] and s['hp']<=50 else 0)+(3 if 'lord' in s['skills'] else 0)+(3 if s['amulet'] else 0)
        s['valley_beast']=max(0,s['valley_beast']-damage);s['power']+=1
        if s['valley_beast']:s['hp']=max(0,s['hp']-max(1,16-(5+s['armor_upgrade']+bonuses.get('armor',0) if s['armor'] else 0)-(6 if s['guard'] else 0)))
        else:s['xp']+=75;s['coins']+=35;s['armor']=s['armor'] if s['valley_reward'] else 'Панцирь древних';s['valley_reward']=True;s['events'].append('Побеждён хранитель долины. Получен Панцирь древних.')
        s['guard']=0
    elif k=='sage' and s['region']=='forest' and abs(x+4)+abs(y+3)<=1 and s['sage']=='new':
        s['sage']='active';s['events'].append('Пока Страж невредим, можно сыграть его песню. В бою опасайся каждого третьего удара.')
    elif k=='boss_guard' and s['region']=='forest' and abs(x-6)+abs(y-4)<=1 and s['boss']>0 and s['hp']>0:
        s['guard']=1
    elif k=='attack' and a.get('target')=='boss' and s['region']=='forest' and abs(x-6)+abs(y-4)<=1 and s['boss']>0 and s['hp']>0 and s['sage']=='active':
        damage=(30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+(4 if 'claw' in s['skills'] else 0)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(2 if s['accessory'] else 0)+(5 if 'beast' in s['skills'] and s['hp']<=50 else 0)+(3 if 'lord' in s['skills'] else 0)
        s['echo']=None
        s['boss']=max(0,s['boss']-damage);s['boss_turn']+=1;s['power']+=1
        if s['boss']:
            incoming=30 if s['boss_turn']%3==0 else 12
            if s['guard']:incoming=max(2,incoming//4)
            if s['armor']:incoming=max(1,incoming-3-s['armor_upgrade'])
            s['hp']=max(0,s['hp']-incoming)
        else:
            s['xp']+=100;s['coins']+=50;s['amulet']='Сердце леса';s['sage']='done';s['events'].append('Древний страж побеждён. Получено Сердце леса.')
        s['guard']=0
    elif k=='shadow_step' and 'shadow' in s['skills'] and s['energy']>=20 and s['hp']>0:
        s['energy']-=20;s['guard']=1
    elif k=='forge' and 'artisan' in s['skills'] and abs(x)+abs(y)<=1 and 'Лунный клык' in s['inventory']:
        s['inventory'].remove('Лунный клык');s['weapon']='Лунный коготь';s['xp']+=20
    elif k=='learn':
        skill=a.get('skill');requirements={'claw':s['power']>=4,'renew':s['mercy']>=2,'shadow':s['shadow']>=2,'artisan':s['craft']>=1,'alchemy':len(s['herbs'])>=2,'mystic':s['xp']>=60,'tracker':s['wolf']==0,'beast':s['power']>=12,'lord':s['sage']=='done','anomaly':s['valley_reward']}
        if skill not in requirements or not requirements[skill] or skill in s['skills']:raise ValueError()
        s['skills'].append(skill);s['events'].append('Освоена новая способность.')
    elif k=='renew' and 'renew' in s['skills'] and s['energy']>=25 and 0<s['hp']<100:
        s['energy']-=25;s['hp']=min(100,s['hp']+25)
    elif k=='buy' and s['region']=='cradle' and abs(x-2)+abs(y-1)<=1:
        item=a.get('item');prices={'Лечебная трава':5,'Деревянный коготь':12}
        if item not in prices or s['coins']<prices[item] or (item=='Деревянный коготь' and s['weapon']):raise ValueError()
        s['coins']-=prices[item]
        if item=='Деревянный коготь':s['weapon']=item
        else:s['inventory'].append(item)
    elif k=='sell' and s['region']=='cradle' and abs(x-2)+abs(y-1)<=1:
        item=a.get('item');prices={'Лечебная трава':2,'Клык':4,'Лунный клык':10}
        if item not in prices or item not in s['inventory']:raise ValueError()
        s['inventory'].remove(item);s['coins']+=prices[item]
    elif k=='travel' and abs(x-8)+abs(y)<=1 and s['region']=='cradle':
        s['region']='forest';s['x']=-8;s['y']=0;s['events'].append('Ты вошёл в Шепчущий лес.')
    elif k=='travel' and s['region']=='cradle':
        raise ValueError('Портал: подойди ближе к краю карты.')
    elif k=='travel' and abs(x+8)+abs(y)<=1 and s['region']=='forest':
        s['region']='cradle';s['x']=8;s['y']=0
    elif k=='hunt' and s['region']=='cradle' and abs(x-2)+abs(y-1)<=1 and s['quest']!='new':
        if s['hunt']=='new':s['hunt']='active';s['events'].append('Дымок ищет след у ручья.' if s['companion'] else 'Лиска просит добыть шкуру кабана.')
        elif s['hunt']=='active' and 'Шкура кабана' in s['inventory']:
            s['inventory'].remove('Шкура кабана');s['hunt']='done';s['coins']+=20;s['xp']+=30;s['armor']='Кожаный жилет';s['events'].append('Получен кожаный жилет. Открыт Шепчущий лес.')
        else:raise ValueError()
    elif k=='attack' and a.get('target')=='boar' and s['region']=='cradle' and abs(x-5)+abs(y+3)<=1 and s['boar']>0 and s['hp']>0:
        s['boar']=max(0,s['boar']-((30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+(4 if 'claw' in s['skills'] else 0)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(2 if s['accessory'] else 0)+(5 if 'beast' in s['skills'] and s['hp']<=50 else 0)+(3 if 'lord' in s['skills'] else 0)));s['power']+=1
        if s['boar']:s['hp']=max(0,s['hp']-max(1,12-(3+s['armor_upgrade'] if s['armor'] else 0)-(6 if s['guard'] else 0)))
        else:s['xp']+=35;s['coins']+=12;s['inventory'].append('Шкура кабана');s['events'].append('Кабан побеждён.')
    elif k=='attack' and a.get('target')=='forest_wolf' and s['region']=='forest' and abs(x-1)+abs(y-2)<=1 and s['forest_wolf']>0 and s['hp']>0:
        s['forest_wolf']=max(0,s['forest_wolf']-((30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+(4 if 'claw' in s['skills'] else 0)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(2 if s['accessory'] else 0)+(5 if 'beast' in s['skills'] and s['hp']<=50 else 0)+(3 if 'lord' in s['skills'] else 0)));s['power']+=1
        if s['forest_wolf']:s['hp']=max(0,s['hp']-max(1,14-(5+s['armor_upgrade']+bonuses.get('armor',0) if s['armor'] else 0)-(6 if s['guard'] else 0)))
        else:s['xp']+=45;s['coins']+=18;s['inventory'].append('Лунный клык');s['events'].append('Лунный волк побеждён.')
    elif k=='move':
        dx,dy=a.get('dx'),a.get('dy')
        water_low=s['region']=='cradle' and x>=dam82.X-1 and bool(water_rev)
        if a.get('analog') is True:
            distance=terrain.glide(s,dx,dy,water_low)
            total=s.get('pace',0)+distance
            s['pace']=total%1000
            if total<1000:k='drift'
        else:
            s.update(sx=0,sy=0)
            if type(dx) is not int or type(dy) is not int or abs(dx)+abs(dy)!=1: raise ValueError()
            if terrain.blocked(s['region'],x+dx,y+dy,s['rain76']['gate'],water_low,chapel_lit=chapel120.is_lit(s)):raise ValueError()
            if max(abs(x+dx),abs(y+dy))>frontier.EDGE:raise ValueError()
            s['x']=x+dx;s['y']=y+dy
        if not raincity.quarter(s):continent.arrive(s)
        else:continent.reveal(s)
        raincity.arrive(s,water_low)
        frontier.step(s)
        ranges.discover(s)
    elif k=='choice' and s['region']=='cradle' and abs(x-2)+abs(y-1)<=1 and s['quest']=='new':
        v=a.get('value')
        if v not in ('help','steal','leave'):raise ValueError()
        s['quest']=v
        if v=='help':
            s['mercy']+=2;s['inventory'].append('Лечебная трава');s['events'].append('Ты помог Лиске. Она доверяет тебе.')
        elif v=='steal':
            s['shadow']+=2;s['coins']+=5;s['events'].append('Лиска запомнила кражу.')
        else:s['events'].append('Ты оставил Лиску одну.')
    elif k=='gather' and (x,y) in [(1,3),(-4,-2),(5,4)] and [x,y] not in s['herbs']:
        s['herbs'].append([x,y]);s['inventory'].append('Лечебная трава');s['xp']+=3
    elif k=='heal' and 'Лечебная трава' in s['inventory'] and s['hp']<100:
        s['inventory'].remove('Лечебная трава');s['hp']=min(100,s['hp']+30)
    elif k=='craft' and abs(x)+abs(y)<=1 and 'Клык' in s['inventory'] and s['weapon'] not in ('Костяной коготь','Лунный коготь'):
        s['inventory'].remove('Клык');s['weapon']='Костяной коготь';s['craft']+=1;s['xp']+=10;s['events'].append('Создан костяной коготь.')
    elif k=='guard' and s['region']=='cradle' and abs(x+3)+abs(y-2)<=1 and s['wolf']>0 and s['hp']>0 and not s['guard']:
        s['guard']=1
    elif k=='attack' and a.get('target') in (None,'wolf') and s['region']=='cradle' and abs(x+3)+abs(y-2)<=1 and s['wolf']>0 and s['hp']>0:
        s['wolf']=max(0,s['wolf']-((30 if s['weapon']=='Пламенный коготь' else 48 if s['weapon']=='Обсидиановый коготь' else 42 if s['weapon']=='Коготь глубин' else 36 if s['weapon']=='Морозный коготь' else 30 if s['weapon']=='Пепельный коготь' else 24 if s['weapon']=='Лунный коготь' else 18 if s['weapon']=='Костяной коготь' else 15 if s['weapon'] else 12)+(4 if 'claw' in s['skills'] else 0)+2*s['weapon_upgrade']+bonuses.get('weapon',0)+bonuses.get('accessory',0)+(2 if s['accessory'] else 0)+(5 if 'beast' in s['skills'] and s['hp']<=50 else 0)+(3 if 'lord' in s['skills'] else 0)));s['power']+=1
        if s['wolf']:s['hp']=max(0,s['hp']-max(1,(3 if s['guard'] else 9)-s['armor_upgrade']))
        else:s['xp']+=25;s['coins']+=8;s['inventory'].append('Клык');s['events'].append('Лесной зверь побеждён.')
        s['guard']=0
    elif k=='return_home' and not s['hp']:
        s.update(x=0,y=0,hp=100,energy=100,guard=0)
        s['events'].append('Ты пришёл в себя у костра.')
    elif k=='rest' and abs(x)+abs(y)<=1:s['hp']=100;s['energy']=100
    else:raise ValueError()
    if (k in ('move','drift') or s['region']!=old['region'] or not s['hp']) and s['embers']['lane'] is not None:
        s['embers'].update(lane=None,step=0)
    if k not in ('move','drift') and (s['region']!=old['region'] or (x,y)!=(s['x'],s['y']) or k=='return_home'):
        s.update(sx=0,sy=0)
    realm.after(s,a,old)
    if k=='attack':
        s['guard']=int(old.get('technique')=='lord')
        foe=a.get('target') or 'wolf'
        s['streak']=s['streak']+1 if s.get('last_foe')==foe else 1
        s['last_foe']=foe
        if s['streak']==3:
            s['streak']=0
            if s['hp']>0:
                s['energy']=min(100,s['energy']+8)
                s['hp']=min(100,s['hp']+4)
        if not s['hp'] or not s.get(foe):s['streak']=0
    elif k in ('rest','return_home','move'):s['streak']=0
    for enemy,hp in before.items():
        if k in ('rescue','guide','echo_pact','valley_pass'):continue
        if hp>0 and s.get(enemy)==0:
            s['daily']['kills']+=1;s['daily']['resolve']+=1
            if enemy in [v[0] for v in REPLAY.values()]:s['boss_kills']+=1;s['essence']+=2
        if hp>0 and s.get(enemy)==0 and len(s['loot'])<100:
            roll=secrets.randbelow(1000);rank=5 if roll<2 else 4 if roll<15 else 3 if roll<65 else 2 if roll<215 else 1 if roll<515 else 0
            slot=secrets.choice(('weapon','armor','accessory'))
            theme={'cradle':'Охотник','forest':'Лесной страж','valley':'Древний','ash':'Пламя','ice':'Мороз','ruins':'Глубины','under':'Обсидиан','forbidden':'Изгнанник','ancient':'Прародитель','ascended':'Вознесённый'}.get(s['region'],'Странник')
            names={'weapon':'Коготь','armor':'Панцирь','accessory':'Талисман'}
            item=dict(id=secrets.token_hex(8),slot=slot,name=secrets.choice({'weapon':WEAPONS,'armor':ARMORS,'accessory':ACCESSORIES}[slot]),set=theme,rarity=('Обычный','Необычный','Редкий','Эпический','Легендарный','Мифический')[rank],bonus=1+rank*2+secrets.randbelow(3),value=5+rank*5)
            s['loot'].append(item);s['events'].append('Добыча: '+item['name']+' · '+item['rarity'])
    wild.track(s,k,old)
    witness.observe(s,old)
    fireflies.progress(s,k,resolved)
    paths=None
    if s['hunts']['run'] and not wild.safe(s['region'],s['x'],s['y']):
        paths=wild.pursuit(s['region'],(s['x'],s['y']))
    hunt.after(s,k,old,paths)
    cycles.lineage.observe(s,k)
    siege.check(s)
    if k=='move':siege.start(s)
    if k!='drift':deeds.mark(s,a)
    score=s['hunts']['stats'].get('waves',0)-waves_before+int(s['daily']['resolve']>resolved)
    if k=='village':score+=dict(discover=5,build=3,collect=2,harvest=1).get(a.get('op'),0)
    banners.contribute(conn,s,score)
    s['events']=s['events'][-60:]
    return s
SAVE_KEY=os.getenv('PURR_SAVE_KEY','').encode()
YANDEX_ORIGIN=os.getenv('PURR_YANDEX_ORIGIN','')
def checkpoint(t,state,water_rev=0):
    result=signed_state(t,state)
    now=time.time()
    return dict(result,server_now=now,rain=raincity.view(state,water_rev),dispatch140=patrol140.view(state),field86Panel=field86.view(state),dojo=dojo.view(state),archWeapon=arch_weapon.view(state),instinct=instinct.view(state,now),witness=witness.view(state),journey=wayfarers.view(state,now),frontier=dict(edge=frontier.EDGE,caches=ranges.CACHES,walls=ranges.WALLS,stones=frontier.STONES,lines=frontier.LINES[realm.ZONES.index(state['region'])][:len(state['remnants'].get(state['region'],[]))]),archive=cycles.view(state),rewards=fireflies.view(state),honors=hunt.view(state),camp=hearth.view(state),depth=depths.view(state) if state['region'] in state['village']['choices'] and realm.near(state,*hearth.site(state['region'])) else None,ranks=deeds.list_next(state),orders=deeds.orders(state)) if 'bell' in state else result

def signed_state(t,state):
    if storage.URL:return dict(state,persistent=True,gold_shop=billing.available())
    if not SAVE_KEY:return state
    payload=json.dumps(state,ensure_ascii=False,separators=(',',':'))
    signature=hmac.digest(SAVE_KEY,(t+'|'+payload).encode(),'sha256').hex()
    return dict(state,checkpoint=[payload,signature],persistent=bool(storage.URL))

def recover(t,backup):
    if not SAVE_KEY or not t or not isinstance(backup,list) or len(backup)!=2:raise ValueError()
    payload,signature=backup
    if not isinstance(payload,str) or not isinstance(signature,str):raise ValueError()
    expected=hmac.digest(SAVE_KEY,(t+'|'+payload).encode(),'sha256').hex()
    if not hmac.compare_digest(expected,signature):raise ValueError()
    return migrate(json.loads(payload))

class Handler(BaseHTTPRequestHandler):
    def platform(self):
        return bool(YANDEX_ORIGIN and self.headers.get('Origin')==YANDEX_ORIGIN)
    def end_headers(self):
        if self.platform():
            self.send_header('Access-Control-Allow-Origin',YANDEX_ORIGIN)
            self.send_header('Access-Control-Allow-Headers','Content-Type, X-Purr-Slot, X-Purr-Watch')
            self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
            self.send_header('Vary','Origin')
        super().end_headers()
    def do_OPTIONS(self):
        self.send_response(204 if self.platform() else 403)
        self.end_headers()
    def accepts_gzip(self):
        for item in self.headers.get('Accept-Encoding','').lower().split(','):
            coding,_,params=item.strip().partition(';')
            if coding.strip()=='gzip':return not re.search(r'q\s*=\s*0(?:\.0*)?\s*$',params)
        return False

    def reply(self,obj,status=200,cookie=None,html=False):
        b=obj if html else json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
        self.send_response(status);self.send_header('Content-Type','text/html; charset=utf-8' if html else 'application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        if len(b)>1024 and self.accepts_gzip():
            b=gzip.compress(b,compresslevel=2,mtime=0)
            self.send_header('Content-Encoding','gzip')
        tg=getattr(self,'telegram',False)
        if not tg:self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' https://telegram.org; frame-ancestors "+('https://web.telegram.org https://*.telegram.org' if tg else "'none'"))
        if cookie:self.send_header('Set-Cookie','purr='+cookie+'; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000'+('; Secure' if self.headers.get('X-Forwarded-Proto')=='https' else ''))
        self.send_header('Content-Length',str(len(b)));self.end_headers()
        if self.command!='HEAD':self.wfile.write(b)
    def token(self):
        if self.platform():
            slot=self.headers.get('X-Purr-Slot','')
            return 'ya:'+slot if re.fullmatch('[a-f0-9]{64}',slot) else None
        try:
            c=SimpleCookie(self.headers.get('Cookie',''));return c['purr'].value if 'purr' in c else None
        except Exception:return None
    def do_HEAD(self):
        if urlparse(self.path).path in ('/','/healthz','/telegram') or urlparse(self.path).path[1:] in STATIC:
            return self.do_GET()
        self.send_error(404)

    def do_GET(self):
        path=urlparse(self.path).path
        if path in ('/','/telegram'):
            html=(ROOT/'index.html').read_bytes()
            if path=='/telegram':
                html=html.replace(b'<!--platform-->',b'<script src="https://telegram.org/js/telegram-web-app.js"></script>')
                # Telegram Web embeds the Mini App in an iframe.
                self.telegram=True
            return self.reply(html,html=True)
        name=path[1:]
        if name in STATIC:
            mime=STATIC[name]
            path_on_disk=ROOT/ATLAS.get(name,name)
            stat=path_on_disk.stat()
            text=mime.startswith(('text/','application/json','application/javascript'))
            zipped=text and self.accepts_gzip() and stat.st_size>1024
            tag='"%x-%x-%d"'%(stat.st_mtime_ns,stat.st_size,zipped)
            hit=self.headers.get('If-None-Match')==tag
            self.send_response(304 if hit else 200)
            self.send_header('Cache-Control','public, max-age=0, must-revalidate')
            self.send_header('ETag',tag)
            self.send_header('Vary','Accept-Encoding')
            if hit:
                self.end_headers();return
            body=static_bytes(name,tag,zipped)
            self.send_header('Content-Type',mime)
            self.send_header('X-Content-Type-Options','nosniff')
            if zipped:self.send_header('Content-Encoding','gzip')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            if self.command!='HEAD':self.wfile.write(body)
            return
        if path in ('/PURR-Yandex.zip','/PURR-Ember.zip','/PURR-Promo.zip'):
            body={'/PURR-Yandex.zip':yandex,'/PURR-Ember.zip':ember_pack,'/PURR-Promo.zip':promo_pack}[path]()
            self.send_response(200)
            self.send_header('Content-Type','application/zip')
            self.send_header('Content-Disposition','attachment; filename="'+path[1:]+'"')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path=='/healthz':
            with db() as c:c.execute('SELECT 1').fetchone()
            return self.reply({'status':'ok','version':'1.6.0-preview.1','storage':'postgres' if storage.URL else 'sqlite','backup':bool(SAVE_KEY)})
        if path=='/arena-watch':
            t=self.token()
            if not t:return self.reply({'error':'Сначала войди в игру.'},401)
            codes=self.headers.get_all('X-Purr-Watch',[])
            with db() as c:
                if not c.execute('SELECT 1 FROM players WHERE token=?',(t,)).fetchone():
                    return self.reply({'error':'Сначала войди в игру.'},401)
                out=spectate89.view(c,codes[0],time.time()) if len(codes)==1 else None
            if out is None:return self.reply({'error':'Показ недоступен.'},404)
            return self.reply(out)
        if path=='/arena-trials':
            t=self.token()
            if not t:return self.reply({'error':'Сначала войди в игру.'},401)
            with db() as c:
                row=c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()
                if not row:return self.reply({'error':'Сначала войди в игру.'},401)
                out=trials89.view(c,t,json.loads(row[0]),time.time())
            return self.reply(out)
        if path in ('/arena-replays','/arena-replay'):
            t=self.token()
            if not t:return self.reply({'error':'Сначала войди в игру.'},401)
            now=time.time()
            with db() as c:
                if not c.execute('SELECT 1 FROM players WHERE token=?',(t,)).fetchone():
                    return self.reply({'error':'Сначала войди в игру.'},401)
                if path=='/arena-replays':return self.reply({'entries':replay89.list_for(c,t,now),'days':30})
                try:ids=parse_qs(urlparse(self.path).query,max_num_fields=4).get('id',[])
                except ValueError:ids=[]
                data=replay89.detail(c,t,ids[0],now) if len(ids)==1 else None
                if not data:return self.reply({'error':'Повтор недоступен.'},404)
                return self.reply(data)
        if path=='/world':
            t=self.token()
            with db() as c:
                r=c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()
                water_rev=dam82.revision(c)
            if not r:return self.reply({'error':'Unauthorized'},401)
            s=migrate(json.loads(r[0]),water_rev);touch(t,s)
            with lock:
                result=dict(server_time=time.time(),duel=duel_view(t),raid=raid_view() if s['region']=='cradle' else None,players=[p for key,(_,p) in presence.items() if key!=t and p['region']==s['region']][:60],chat=[m for m in chat if m['region']==s['region']][-30:])
            with db() as c:
                c.execute('BEGIN IMMEDIATE')
                result['self_state']=checkpoint(t,s,dam82.revision(c))
                present=active_players()
                result['party']=fellowship.view(c,t,s,present,time.time())
                result['arena']=arena.view(c,t,{k:p for k,p in present.items() if k!=t},time.time(),s)
                result['team88']=team88.view(c,t,time.time(),present)
                result['expedition']=rain_expedition.view(c,t,s,present,time.time())
                result['watch']=watchfire.status(c,s)
                result['banners']=banners.standings(c,s)
                row=c.execute('SELECT balance FROM region_supply WHERE zone=?',(s['region'],)).fetchone()
                result['swap']=exchange.view(c,t)
                result['jobs87']=contracts87.view(c,t,s,time.time())
                result['clan87']=clan87.view(c,t,s,present,time.time())
                result['convoy']=caravan.view(c,s)
                result['supply']=row[0] if row else 0
                result['leaders']=[dict(name=name,rating=rating) for name,rating in c.execute('SELECT name,rating FROM standings ORDER BY rating DESC LIMIT 10')]
                if s['region']=='city':
                    result['market']=[dict(id=i,item=json.loads(item),price=price,mine=seller==t) for i,seller,item,price in c.execute('SELECT id,seller,item,price FROM market LIMIT 100')]
            return self.reply(result)
        return self.reply({'error':'Not found'},404)
    def load_player(self,backup):
        t=self.token()
        if self.platform() and not t:raise ValueError()
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            row=c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()
            water_rev=dam82.revision(c)
            if row:
                s=migrate(json.loads(row[0]),water_rev)
            else:
                if backup is not None:
                    s=migrate(recover(t,backup),water_rev)
                else:
                    if not self.platform():t=secrets.token_urlsafe(32)
                    s=migrate(fresh())
                    night.begin(s)
                c.execute('INSERT INTO players VALUES (?,?)',(t,json.dumps(s)))
            cycles.accrue(s)
            c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),t))
        touch(t,s)
        self.reply(checkpoint(t,s,water_rev),cookie=None if self.platform() else t)
    def do_POST(self):
        path=urlparse(self.path).path
        if path not in ('/act','/state','/receipt'):return self.reply({'error':'Not found'},404)
        origin=self.headers.get('Origin')
        if origin and not self.platform() and urlparse(origin).netloc!=self.headers.get('Host'):return self.reply({'error':'Недопустимый источник'},403)
        try:
            consumed=[];arena_only=False;expedition=None;jobs87=None;camp87=None;match88=None;trials=None
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=(524288 if path in ('/state','/receipt') else 2048):raise ValueError()
            a=json.loads(self.rfile.read(size))
            if not isinstance(a,dict):raise ValueError()
            if path=='/state':return self.load_player(a.get('checkpoint'))
            with db() as c:
                c.execute('BEGIN IMMEDIATE');t=self.token()
                r=c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()
                if not r:return self.reply({"error":"Перезагрузи игру для восстановления"},401)
                with lock:
                    now=time.monotonic()
                    if len(hits)>10000:
                        for key in list(hits):
                            if now-hits[key][0]>60:del hits[key]
                    start,count=hits.get(t,(now,0))
                    if now-start>60:start,count=now,0
                    if count>=240:return self.reply({'error':'Слишком много действий'},429)
                    hits[t]=(start,count+1)
                if path=='/receipt':
                    if not self.platform():raise ValueError()
                    s=migrate(json.loads(r[0]))
                    consumed=billing.credit(c,s,a.get('signature'))
                elif a.get('kind') in clan87.ACTIONS:
                    s=migrate(json.loads(r[0]))
                    now=time.time();present=active_players()
                    clan87.action(c,t,s,a,present,now)
                    camp87=clan87.view(c,t,s,present,now)
                elif a.get('kind') in contracts87.APPLY:
                    s=migrate(json.loads(r[0]))
                    now=time.time()
                    contracts87.action(c,t,s,a,now,migrate)
                    jobs87=contracts87.view(c,t,s,now)
                elif a.get('kind') in exchange.KINDS:
                    s=migrate(json.loads(r[0]))
                    with lock:
                        partner=next((k for k,(stamp,p) in presence.items() if p['id']==a.get('id') and time.monotonic()-stamp<20),None)
                    exchange.apply(c,t,s,a,partner)
                elif a.get('kind') in ('market_list','market_buy','market_cancel'):
                    s=migrate(json.loads(r[0]));kind=a['kind']
                    if s['region']!='city':raise ValueError()
                    if kind=='market_list':
                        item=next((i for i in s['loot'] if i['id']==a.get('id')),None);price=a.get('price')
                        if not item or item.get('crafted') or item['id'] in s['equipped_loot'].values() or type(price)!=int or not 1<=price<=100000 or c.execute('SELECT COUNT(*) FROM market WHERE seller=?',(t,)).fetchone()[0]>=10:raise ValueError()
                        s['loot'].remove(item);c.execute('INSERT INTO market VALUES (?,?,?,?)',(item['id'],t,json.dumps(item),price))
                    else:
                        row=c.execute('SELECT seller,item,price FROM market WHERE id=?',(a.get('id'),)).fetchone()
                        if not row or len(s['loot'])>=100:raise ValueError()
                        seller,item,price=row
                        if kind=='market_cancel':
                            if seller!=t:raise ValueError()
                        else:
                            if seller==t or s['coins']<price:raise ValueError()
                            sr=c.execute('SELECT state FROM players WHERE token=?',(seller,)).fetchone()
                            if not sr:raise ValueError()
                            other=migrate(json.loads(sr[0]));other['coins']+=price;s['coins']-=price
                            trade=dict(item=json.loads(item)['name'],price=price,time=int(time.time()))
                            for actor in (s,other):actor['deals']=(actor.get('deals',[])+[dict(trade,side='buy' if actor is s else 'sell')])[-20:]
                            c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(other),seller))
                        s['loot'].append(json.loads(item));c.execute('DELETE FROM market WHERE id=?',(a.get('id'),))
                elif a.get('kind') in ('duel_invite','duel_accept','duel_decline','duel_attack','duel_leave'):
                    s=migrate(json.loads(r[0]));kind=a['kind']
                    with lock:
                        duel_view(t)
                        target=next((k for k,(_,p) in presence.items() if p['id']==a.get('id')),None)
                        if target:duel_view(target)
                        if kind=='duel_invite':
                            if not target or target==t or t in duels or target in duels or presence[target][1]['region']!=s['region']:raise ValueError()
                            duel_invites.setdefault(target,{})[t]=time.time()+60
                        elif kind=='duel_decline':duel_invites.get(t,{}).pop(target,None)
                        elif kind=='duel_accept':
                            if not target or target==t or t in duels or target in duels or duel_invites.get(t,{}).get(target,0)<time.time() or presence[target][1]['region']!=s['region']:raise ValueError()
                            d=dict(hp={t:100,target:100},last={},expires=time.time()+180)
                            duels[t]=duels[target]=d;duel_invites.pop(t,None)
                        else:
                            d=duels.get(t)
                            if not d:raise ValueError()
                            other=next(k for k in d['hp'] if k!=t)
                            if kind=='duel_attack':
                                if time.time()-d['last'].get(t,0)<2:raise ValueError()
                                d['last'][t]=time.time();d['hp'][other]=max(0,d['hp'][other]-20)
                            if kind=='duel_leave' or d['hp'][other]==0:
                                row=c.execute('SELECT state FROM players WHERE token=?',(other,)).fetchone()
                                if not row:raise ValueError()
                                o=migrate(json.loads(row[0]))
                                winner,loser=(o,s) if kind=='duel_leave' else (s,o)
                                winner['wins']+=1;winner['rating']+=15;loser['losses']+=1;loser['rating']=max(0,loser['rating']-15)
                                c.execute('INSERT INTO standings VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET rating=excluded.rating,name=excluded.name',(o['public_id'],o['name'],o['rating']))
                                c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(o),other))
                                duels.pop(t,None);duels.pop(other,None)
                elif a.get('kind') in team88.OP:
                    s=migrate(json.loads(r[0]))
                    now=time.time();present=active_players()
                    present[t]=public_player(t,s)
                    team88.action(c,t,s,a,now,present)
                    match88=team88.view(c,t,now,present)
                elif a.get('kind') in arena.ACTIONS:
                    s=migrate(json.loads(r[0]))
                    present=active_players()
                    now=time.time()
                    arena.action(c,t,s,a,present,now)
                    result=arena.view(c,t,{k:p for k,p in present.items() if k!=t},now)
                    arena_only=True
                elif a.get('kind') in rain_expedition.OP:
                    s=migrate(json.loads(r[0]))
                    now=time.time();present=active_players()
                    rain_expedition.action(c,t,s,a,present,now)
                    expedition=rain_expedition.view(c,t,s,present,now)
                elif a.get('kind') in trials89.MODES:
                    s=migrate(json.loads(r[0]))
                    now=time.time()
                    trials89.action(c,t,s,a,now)
                    trials=trials89.view(c,t,s,now)
                elif a.get('kind') in arch_weapon.ACTIONS:
                    s=migrate(json.loads(r[0]))
                    arch_weapon.action(s,a)
                elif a.get('kind') in dojo.ACTIONS:
                    s=migrate(json.loads(r[0]))
                    dojo.apply(s,a)
                elif a.get('kind') in fellowship.ACTIONS:
                    s=migrate(json.loads(r[0]))
                    fellowship.action(c,t,s,a,active_players(),time.time(),migrate,realm.note)
                elif a.get('kind') in ('raid_attack','raid_guard'):
                    s=migrate(json.loads(r[0]))
                    if (s['region']!='cradle' or not realm.near(s,6,5) or s['hp']<=0 or s['echo'] or s.get('moon')
                        or s['hunts']['run'] or s['bell']['battle'] or s['embers']['lane'] is not None):raise ValueError()
                    with lock:
                        raid_view()
                        now=time.time()
                        if raid['hp']<=0:raise ValueError('Зверь уже повержен.')
                        if now-s.get('raid_at',0)<2:raise ValueError('Пауза между ударами: 2 секунды.')
                        warned=raid_warning(raid['turn'])
                        guarded=a['kind']=='raid_guard'
                        if (a.get('round')!=raid['round'] or a.get('turn')!=raid['turn']
                            or guarded and not warned):
                            raise ValueError('Ход уже изменился. Посмотри, что делает зверь.')
                        s['raid_at']=now
                        damage=min(raid['hp'],15+min(25,s['xp']//30)+2*s['weapon_upgrade'])
                        if s.get('element')==realm.ENEMIES['raid']['weak']:damage=min(raid['hp'],damage+7)
                        if guarded:
                            damage=min(raid['hp'],max(9,damage*2//3))
                        s['raid_hit']=damage
                        raid['hp']-=damage
                        raid['turn']+=1
                        raid['contributors'][t]=raid['contributors'].get(t,0)+damage
                        if raid['hp']:
                            loss=3 if guarded else (25 if warned else 10) if raid['hp']<=RAID_HP//2 else (19 if warned else 6)
                            s['hp']=max(0,s['hp']-loss)
                        if raid['hp']==0:
                            for key,amount in raid['contributors'].items():
                                if key==t:other=s
                                else:
                                    row=c.execute('SELECT state FROM players WHERE token=?',(key,)).fetchone()
                                    if not row:continue
                                    other=migrate(json.loads(row[0]))
                                other['xp']+=max(5,amount//2);other['coins']+=max(1,amount//5)
                                other['events'].append('Совместная охота завершена. Вклад: '+str(amount)+forgepath.claim(other,'raid'))
                                if key!=t:c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(other),key))
                            raid['ready']=now+90
                elif a.get('kind')=='chat':
                    s=migrate(json.loads(r[0]));msg=a.get('text')
                    if not isinstance(msg,str) or not 1<=len(msg.strip())<=160:raise ValueError()
                    with lock:
                        now=time.time()
                        if now-s.get('chat_at',0)<2:raise ValueError()
                        s['chat_at']=now;chat.append(dict(sender=s['public_id'],at=now,name=s['name'],text=msg.strip(),region=s['region']));del chat[:-200]
                else:
                    s=json.loads(r[0])
                    now=time.time()
                    if a.get('kind')=='move':
                        if now-s.get('step_at',0)<.24:
                            return self.reply({'error':'Шаг ещё не закончен'},429)
                        s['step_at']=now
                    prior=s.get('chronicle',[])
                    known={item['id'] for item in prior}
                    if a.get('kind') in ('caravan_give','caravan_claim'):caravan.run(c,migrate(s),a)
                    else:s=act(s,a,c)
                    for event in s['chronicle']:
                        if event['id'] in known:continue
                        c.execute('INSERT INTO history VALUES (?,?,?)',(event['id'],s['public_id'],json.dumps(event)))
                        if event['kind']=='errand':
                            c.execute('INSERT INTO region_supply VALUES (?,?) ON CONFLICT(zone) DO UPDATE SET balance=region_supply.balance+excluded.balance',(s['region'],event['change']['stock']))
                    if a.get('kind')=='rest':
                        row=c.execute('SELECT balance FROM region_supply WHERE zone=?',(s['region'],)).fetchone()
                        if row and row[0]>0 and s.get('supply_day')!=s['daily']['day']:
                            s['inventory'].append('Лечебная трава')
                            s['supply_day']=s['daily']['day']
                            s['events'].append('Поселение делится запасами · лечебная трава')
                if not arena_only:
                    if s['wins']+s['losses']>0:
                        c.execute('INSERT INTO standings VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET rating=excluded.rating,name=excluded.name',(s['public_id'],s['name'],s['rating']))
                    c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),t))
                water_rev=dam82.revision(c)
            touch(t,s)
            if arena_only:return self.reply(dict(arena_match=result['match'],arena=result,now=result['now']))
            response=checkpoint(t,s,water_rev)
            if path=='/receipt':response['consumed']=consumed
            if expedition is not None:response['expedition']=expedition
            if jobs87 is not None:response['jobs87']=jobs87
            if camp87 is not None:response['clan87']=camp87
            if match88 is not None:response['team88']=match88
            if trials is not None:response['trials89']=trials
            self.reply(response)
        except (ValueError,TypeError) as e:self.reply({'error':str(e) if isinstance(e,ValueError) and str(e).startswith(('Дозорный рейс:','Оружейная проба:','Испытание:','Клан:','Заказы:','Вылазка:','Город:','Арена:','Тренировка:','Группа:','Портал','Ход уже изменился.','Пауза между ударами:','Зверь уже повержен.')) else 'Действие недоступно'},400)
def start_database():
    if not storage.URL:return
    # The original Render service has a no-op build command. Use a private, ephemeral
    # wheel directory until its build command installs requirements.txt.
    if os.getenv('RENDER'):
        import importlib.util
        if importlib.util.find_spec('psycopg2') is None:
            import subprocess,sys,tempfile
            folder=tempfile.mkdtemp(prefix='purr-pg-')
            env={k:os.environ[k] for k in ('PATH','HOME','LANG') if k in os.environ}
            subprocess.run([sys.executable,'-m','pip','--isolated','install','--only-binary=:all:',
                '--disable-pip-version-check','--no-deps','--target',folder,'-r',str(ROOT/'requirements.txt')],
                env=env,check=True,timeout=90)
            sys.path.insert(0,folder)
    with db() as c:c.execute('SELECT 1')

if __name__=='__main__':
    start_database()
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
