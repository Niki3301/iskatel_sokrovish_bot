import concurrent.futures
import json
from pathlib import Path
import tempfile
import unittest

import contracts87 as j
import server, storage, vault

class Orders(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp=Path(temp.name)
        self.db=self.temp/'jobs.db'
        with storage.database(self.db) as c:
            for t,coins in zip('abc',(40,0,0)):
                s=server.migrate(dict(server.fresh(),region='cradle',x=24,y=22,name=t,coins=500,craft_tokens87=coins))
                s['inventory']=['Лечебная трава']*2 if t!='a' else []
                c.execute('INSERT INTO players VALUES (?,?)',(t,json.dumps(s)))

    def state(self,t):
        with storage.database(self.db) as c:
            return j.read_player(c,t,server.migrate)

    def act(self,t,op,now=1,**data):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            s=j.read_player(c,t,server.migrate)
            j.action(c,t,s,dict(kind='job87_'+op,**data),now,server.migrate)
            j.save_player(c,t,s)

    def create(self,**params):
        spec=dict(recipe='salve',dest='depot',price=12,nonce='0000000000000001')
        spec.update(params)
        self.act('a','create',**spec)
        with storage.database(self.db) as c:
            return c.execute('SELECT id FROM contracts87 WHERE nonce=?',(spec['nonce'],)).fetchone()[0]

    def go(self,t,p):
        with storage.database(self.db) as c:
            s=j.read_player(c,t,server.migrate);s.update(x=p[0],y=p[1])
            j.save_player(c,t,s)

    def test_fund_uses_only_gathered_herbs_and_is_bounded(self):
        with storage.database(self.db) as c:
            s=j.read_player(c,'a',server.migrate);s['inventory']=['Лечебная трава']*4;j.save_player(c,'a',s)
        for _ in range(3):self.act('a','fund')
        with self.assertRaises(ValueError):self.act('a','fund')
        s=self.state('a')
        self.assertEqual((s['coins'],s[j.BAL],s['inventory']),(500,64,['Лечебная трава']))
        self.act('a','fund',now=86401)
        self.assertEqual(self.state('a')[j.BAL],72)

    def test_orders_settle_once_and_use_the_product(self):
        id=self.create()
        self.assertEqual(self.create(),id)
        self.assertEqual(self.state('a')['craft_tokens87'],28)
        with self.assertRaises(ValueError):self.act('a','take',id=id,rev=0)
        self.act('b','take',id=id,rev=0)
        with self.assertRaises(ValueError):self.act('c','craft',id=id,rev=1)
        self.act('b','craft',id=id,rev=1)
        self.assertEqual(self.state('b')['inventory'],['Лечебная трава'])
        with self.assertRaises(ValueError):self.act('a','cancel',id=id,rev=2)
        with self.assertRaises(ValueError):self.act('b','deliver',id=id,rev=2)
        self.go('b',j.DEST['depot']);self.act('b','deliver',id=id,rev=2)
        self.assertEqual(self.state('a')['inventory'],['Походная мазь'])
        self.assertEqual(self.state('b')['craft_tokens87'],12)
        with self.assertRaises(ValueError):self.act('b','deliver',id=id,rev=2)
        with storage.database(self.db) as c:
            a=j.read_player(c,'a',server.migrate);a['hp']=40;j.save_player(c,'a',a)
        self.act('a','use',recipe='salve')
        self.assertEqual((self.state('a')['hp'],self.state('a')['inventory']),(75,[]))

    def test_cancel_before_craft_and_expired_shipment_return(self):
        id=self.create();self.act('b','take',id=id,rev=0);self.act('a','cancel',id=id,rev=1)
        self.assertEqual(self.state('a')['craft_tokens87'],40)
        id=self.create(nonce='0000000000000002');self.act('b','take',id=id,rev=0);self.act('b','craft',id=id,rev=1)
        with self.assertRaises(ValueError):self.act('a','cancel',now=20,id=id,rev=2)
        self.act('a','cancel',now=j.TTL+2,id=id,rev=2)
        self.assertEqual(self.state('a')['craft_tokens87'],40)
        self.assertIn('Походная мазь',self.state('b')['inventory'])
        self.assertEqual(self.state('b')['craft_tokens87'],0)

    def test_single_winner_in_simultaneous_booking(self):
        id=self.create()
        def take(t):
            try:self.act(t,'take',id=id,rev=0)
            except ValueError:return None
            return t
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(r is not None for r in pool.map(take,'bc')),1)

    def test_sealed_contract_survives_snapshot_restore(self):
        id=self.create(recipe='tea');self.act('b','take',id=id,rev=0);self.act('b','craft',id=id,rev=1)
        snap=self.temp/'backup.db'
        vault.snapshot(self.db,snap)
        self.db=self.temp/'restored.db';vault.restore(snap,self.db)
        self.go('b',j.DEST['depot']);self.act('b','deliver',id=id,rev=2)
        self.assertIn('Чай дозорного',self.state('a')['inventory'])
        self.assertEqual(self.state('a')['craft_tokens87'],28)

    def test_version_10_reopens_without_losing_saves(self):
        with storage.database(self.db) as c:
            c.execute('DROP TABLE contracts87')
            c.execute('PRAGMA user_version=10')
        with storage.database(self.db) as c:
            self.assertEqual(c.execute('PRAGMA user_version').fetchone()[0],17)
            self.assertEqual(c.execute('SELECT COUNT(*) FROM contracts87').fetchone()[0],0)
        self.assertEqual(self.state('a')['craft_tokens87'],40)
