"""Gameplay invariants against an isolated world, including real simultaneous requests."""
import json, tempfile, threading, unittest
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
import server, realm, storage

def hero(**params):
    s=server.migrate(server.fresh())
    s.update(params)
    return s

class RealmTests(unittest.TestCase):
    def test_population(self):
        for rows,key,total in [(realm.PEOPLE,'name',23),(realm.BOSSES,'key',16)]:
            self.assertEqual(list(range(total)),[p['id'] for p in rows])
            self.assertEqual(len(set(n[key] for n in rows)),total)
        self.assertEqual(len(set(realm.ZONES)),12)
        self.assertEqual({p['zone'] for p in realm.PEOPLE},set(realm.ZONES))
        for p in realm.PEOPLE[5:]:
            s=hero(region=p['zone'],x=p['x'],y=p['y'],stock={p['zone']:1})
            a=dict(kind='errand',npc=p['id'],method='make')
            server.act(s,a)
            self.assertEqual(s['ties'][str(p['id'])],3)
            self.assertEqual(s['chronicle'][-1]['actors'][1],p['name'])
            with self.assertRaises(ValueError):server.act(s,a)

    def test_lairs(self):
        self.assertEqual(len(realm.SIDE),7)
        for z,b in realm.SIDE.items():
            n=next(p for p in realm.PEOPLE[5:] if p['zone']==z)
            for path in ('seal','challenge'):
                s=hero(region=z,x=-5,y=-5,xp=1500,element=b['weak'],stock={z:2},ties={str(n['id']):1})
                for _ in range(25):
                    if path=='challenge':server.act(s,dict(kind='dodge'))
                    server.act(s,dict(kind=path))
                    if s['rivals']:break
                    s['energy']=100
                self.assertEqual(s['rivals'],[b['key']])
                self.assertEqual(s['boss_kills'],int(path=='challenge'))
                with self.assertRaises(ValueError):server.act(s,dict(kind='seal'))

    def test_combat(self):
        self.assertEqual(len(set(realm.SKILLS)),10)
        for skill in realm.SKILLS:
            s=hero(x=-3,y=2,skills=[skill],hp=70,wear=6)
            server.act(s,dict(kind='technique',skill=skill))
            self.assertEqual(s['energy'],85)
            server.act(s,dict(kind='attack'))
            self.assertIsNone(s.get('technique'))
            if skill=='artisan':self.assertEqual(s['wear'],0)
            if skill=='lord':self.assertTrue(s['guard'])
            if skill=='mystic':self.assertEqual(s['energy'],100)
            if skill in ('shadow','tracker','anomaly'):self.assertEqual(s['hp'],70)
        s=hero(x=-3,y=2,skills=['claw'],wolf=24)
        server.act(s,dict(kind='technique',skill='claw'))
        server.act(s,dict(kind='attack'))
        self.assertEqual((s['wolf'],s['daily']['kills'],len(s['loot'])),(0,1,1))
        with self.assertRaises(ValueError):server.act(s,dict(kind='attack'))
        with self.assertRaises(ValueError):server.act(hero(),dict(kind='attack'))
        with self.assertRaises(ValueError):server.act(hero(),dict(kind='technique',skill='claw'))

    def test_fishing(self):
        s=hero(y=8)
        server.act(s,dict(kind='fish'))
        with self.assertRaises(ValueError):server.act(s,dict(kind='fish'))
        s['y']=0
        server.act(s,dict(kind='cook'))
        self.assertIn('Зелье восстановления',s['inventory'])

class LiveWorld(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        for obj,key,value in [(storage,'URL',None),(server,'DB',Path(directory.name)/'test.db'),(server,'presence',{})]:
            p=patch.object(obj,key,value)
            p.start()
            self.addCleanup(p.stop)
        self.http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        threading.Thread(target=self.http.serve_forever,daemon=True).start()
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)

    def call(self,cookie,path='/state',**payload):
        c=HTTPConnection('127.0.0.1',self.http.server_port,timeout=5)
        c.request('GET' if path=='/world' else 'POST',path,json.dumps(payload),{'Cookie':cookie})
        r=c.getresponse()
        data=json.loads(r.read())
        c.close()
        return r.status,data,r.getheader('Set-Cookie','').split(';')[0]

    def player(self,**params):
        status,s,cookie=self.call('')
        self.assertEqual(status,200)
        s.update(params)
        s.pop('checkpoint',None)
        with server.db() as c:
            c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),cookie.split('=',1)[1]))
        return cookie

    def test_sunrise_race(self):
        p=self.player()
        day=self.call(p)[1]['daily']['day']
        def claim(_):return self.call(p,'/act',kind='sunrise',day=day)[0]
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(claim,range(2))),[200,400])
        self.assertTrue(self.call(p)[1]['daily']['sunrise'])

    def test_living_world(self):
        p=realm.PEOPLE[5]
        a=self.player(coins=12,x=p['x'],y=p['y'])
        b=self.player()
        with server.db() as c:
            counts=dict(c.execute('SELECT slot,COUNT(DISTINCT name) FROM item_types GROUP BY slot'))
            self.assertEqual(counts,dict(weapon=56,armor=58,accessory=187))
        self.assertEqual(self.call(a,'/act',kind='errand',npc=5,method='donate')[0],200)
        self.assertEqual(self.call(a)[1]['coins'],4)
        self.assertEqual(self.call(b,'/world')[1]['supply'],1)
        for _ in range(2):
            self.assertEqual(self.call(b,'/act',kind='rest')[1]['inventory'].count('Лечебная трава'),1)
        with server.db() as c:self.assertEqual(sorted(json.loads(r[0])['kind'] for r in c.execute('SELECT details FROM history')),['errand','first_night'])

    def test_caravan(self):
        a=self.player(inventory=['Лечебная трава'])
        b=self.player(stock={'fish':1})
        zone=self.call(a,'/world')[1]['convoy']
        data=dict(day=zone['day'],zone='cradle')
        give=lambda p,item:self.call(p,'/act',kind='caravan_give',item=item,**data)[0]
        claim=lambda p:self.call(p,'/act',kind='caravan_claim',**data)[0]
        self.assertEqual(give(a,'herb'),200)
        self.assertEqual(claim(a),400)
        self.assertEqual(give(a,'herb'),400)
        self.assertEqual(give(b,'fish'),200)
        self.assertEqual(self.call(a,'/world')[1]['supply'],1)
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(claim,[a,a])),[200,400])
        self.assertEqual(claim(b),200)
        self.assertEqual(claim(self.player()),400)
        for player in [a,b]:
            state=self.call(player)[1]
            self.assertEqual((state['xp'],state['coins'],state['essence']),(6,12,1))
            self.assertFalse(state['inventory'] or state['stock'].get('fish'))

    def test_single_sale(self):
        item=dict(id='test-item',name='Талисман',slot='accessory',bonus=1)
        owner=self.player(region='city',loot=[item])
        clients=[self.player(region='city',coins=20) for _ in range(2)]
        self.assertEqual(self.call(owner,'/act',kind='market_list',id=item['id'],price=15)[0],200)
        self.assertEqual(self.call(clients[0],'/act',kind='market_cancel',id=item['id'])[0],400)
        gate=threading.Barrier(2)
        def buy(client):
            gate.wait(timeout=3)
            return self.call(client,'/act',kind='market_buy',id=item['id'])[0]
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(buy,clients)),[200,400])
        states=[self.call(c)[1] for c in [owner,*clients]]
        self.assertEqual(states[0]['coins'],15)
        self.assertEqual(sum(s['coins'] for s in states),40)
        self.assertEqual(sum(len(s['loot']) for s in states),1)
        self.assertEqual(sum(len(s.get('deals',[])) for s in states),2)
        self.assertFalse(self.call(owner,'/world')[1]['market'])

    def test_swap_revision(self):
        def item(key):
            return dict(id=key,slot='weapon',name='Коготь '+key,bonus=2,rarity='Редкий')
        a=self.player(loot=[item('one'),item('two')])
        b=self.player(loot=[item('three')])
        def do(user,kind,status=200,**data):
            self.assertEqual(self.call(user,'/act',kind='swap_'+kind,**data)[0],status)
        def view(user):return self.call(user,'/world')[1]['swap']
        do(a,'open',id=self.call(b)[1]['public_id'],item='one')
        do(b,'edit',rev=view(b)['rev'],item='three')
        old=view(a)['rev']
        do(b,'confirm',rev=old)
        self.assertEqual(view(a)['yes'],[False,True])
        do(a,'edit',rev=old,item='two')
        self.assertEqual(view(a)['yes'],[False,False])
        do(a,'confirm',400,rev=old)
        new=view(b)['rev']
        do(a,'confirm',rev=new)
        do(a,'confirm',400,rev=new)
        do(b,'confirm',rev=new)
        self.assertIsNone(view(a))
        do(b,'confirm',400,rev=new)
        for user,expected in [(a,['one','three']),(b,['two'])]:
            state=self.call(user)[1]
            self.assertEqual([x['id'] for x in state['loot']],expected)
            self.assertEqual(len(state['deals']),1)

    def test_duel(self):
        a,b=self.player(),self.player()
        ida,idb=[self.call(user)[1]['public_id'] for user in [a,b]]
        self.assertEqual(self.call(a,'/act',kind='duel_invite',id=idb)[0],200)
        self.assertEqual(self.call(b,'/act',kind='duel_accept',id=ida)[0],200)
        self.assertEqual(self.call(b,'/act',kind='duel_attack')[0],200)
        self.assertEqual(self.call(a,'/world')[1]['duel']['active']['hp'],80)
        self.assertEqual(self.call(a,'/act',kind='duel_leave')[0],200)
        self.assertEqual(self.call(b)[1]['wins'],1)
        self.assertEqual(len(self.call(a,'/world')[1]['leaders']),2)
