import unittest, json, base64, hmac, sqlite3, time
from unittest.mock import patch
import billing,storage,wild,server,realm

class Patrol(unittest.TestCase):
    def setUp(self):
        self.s=s=server.migrate(server.fresh())
        s.update(x=-4,y=-2,wild_at=0)
        self.m=s['pack'][0]
    def command(self,kind):
        self.s['timers'].clear()
        return server.act(self.s,dict(kind='wild_'+kind,turn=self.m['turn'],foe=self.m['id'],damage=9999))
    def test_chase_and_initiate(self):
        s=self.s
        self.m['x']=-6
        wild.advance(s,10)
        self.assertEqual(wild.distance(s,self.m),1)
        wild.advance(s,12)
        self.assertEqual(self.m['mode'],'warn')
        self.assertEqual(s['hp'],100)
        wild.advance(s,14)
        self.assertLess(s['hp'],100)
        wild.advance(s,16)
        hp=s['hp']
        wild.advance(s,3000)
        self.assertEqual(s['hp'],hp)
    def test_zones(self):
        for z in realm.ZONES:
            self.s.update(region=z,x=0,y=0)
            s=server.migrate(self.s)
            self.assertEqual(len(s['pack']),5)
            s['pack'][0].update(x=1,y=0)
            wild.advance(s,time.time()+4)
            self.assertEqual(s['hp'],100)
            self.assertTrue(all(p['mode']!='warn' for p in s['pack']))
    def test_spare_and_replay(self):
        s=self.s
        self.command('strike')
        self.assertEqual(self.m['hp'],14)
        self.command('strike')
        self.command('spare')
        self.assertEqual((s['mercy_marks'],s['renown']['cradle'],s['daily']['kills']),(1,1,0))
        with self.assertRaises(ValueError):self.command('strike')
    def test_reaction(self):
        wild.advance(self.s,time.time())
        self.command('block')
        self.assertEqual(self.m['hp'],20)
        self.assertEqual(self.s['daily']['guard'],1)
        self.command('strike')
        self.assertEqual(self.m['hp'],2)
        self.command('strike')
        self.assertEqual(self.s['daily']['kills'],1)
    def test_dodge_and_range(self):
        wild.advance(self.s,time.time())
        self.command('dodge')
        self.assertEqual(self.s['energy'],91)
        with self.assertRaises(ValueError):server.act(self.s,dict(kind='wild_strike',turn=0,foe=self.m['id']))
        self.s.update(x=7,y=5)
        with self.assertRaises(ValueError):self.command('strike')
    def test_changing_habits(self):
        for k in ['help','spare']:realm.learn(self.s,k)
        self.assertEqual(wild.identity(self.s),'warden')
        for _ in range(10):realm.learn(self.s,'attack')
        self.assertEqual(wild.identity(self.s),'fang')
    def test_tasks_and_daily(self):
        d=self.s['daily']
        a=dict(kind='contract',task='guard',day=d['day'])
        with self.assertRaises(ValueError):server.act(self.s,a)
        d['guard']=1
        server.act(self.s,a)
        with self.assertRaises(ValueError):server.act(self.s,a)
        server.act(self.s,dict(kind='sunrise',day=d['day'],coins=1000000))
        self.assertLessEqual(self.s['coins'],47)
        with self.assertRaises(ValueError):server.act(self.s,dict(kind='sunrise',day=d['day']))
        d['day']-=1
        self.assertFalse(server.migrate(self.s)['daily']['sunrise'])
    def test_receipt(self):
        s=self.s
        c=sqlite3.connect(':memory:')
        self.addCleanup(c.close)
        for sql in storage.schema:c.execute(sql)
        def sign(who,product):
            raw=json.dumps(dict(algorithm='HMAC-SHA256',data=dict(token='test',product=dict(id=product),developerPayload=who))).encode()
            return '.'.join(base64.b64encode(b).decode() for b in (hmac.digest(b'unit',raw,'sha256'),raw))
        receipt=sign(s['public_id'],billing.PRODUCT)
        with patch.object(billing,'available',return_value=False):
            with self.assertRaises(ValueError):billing.credit(c,s,receipt)
        with patch.object(billing,'available',return_value=True),patch.dict('os.environ',PURR_YA_SECRET='unit'):
            with self.assertRaises(ValueError):billing.credit(c,s,'AAAA.'+receipt.split('.')[1])
            self.assertFalse(billing.credit(c,s,sign('another',billing.PRODUCT)))
            self.assertFalse(billing.credit(c,s,sign(s['public_id'],'other')))
            for _ in range(2):self.assertEqual(billing.credit(c,s,receipt),['test'])
            self.assertEqual(s['coins'],250)
