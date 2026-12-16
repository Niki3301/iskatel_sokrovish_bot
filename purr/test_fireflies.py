import json,unittest
from unittest.mock import patch
import server,fireflies

class Rewards(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.day=self.s['daily']['day']

    def test_wheel(self):
        for slot,(key,n) in enumerate(fireflies.WHEEL):
            s=server.migrate(server.fresh())
            owner=s['bell'] if key=='dust' else s
            old=owner[key]
            a=dict(kind='wheel',day=self.day,slot=-1,coins=99999)
            with patch('fireflies.secrets.randbelow',return_value=slot):
                server.act(s,a)
            self.assertEqual(owner[key],old+n)
            self.assertEqual(s['lantern']['points'],5)
            saved=server.migrate(json.loads(json.dumps(s)))
            with self.assertRaises(ValueError):server.act(saved,a)
            with self.assertRaises(ValueError):server.act(saved,dict(a,day=self.day+1))
            self.assertEqual(saved['lantern']['slot'],slot)
            with patch('time.time',return_value=(self.day+1)*86400+60):
                server.act(saved,dict(a,day=self.day+1))
            self.assertEqual(saved['lantern']['points'],10)

    def test_pass(self):
        s=self.s
        del s['lantern']
        server.migrate(s)
        a=dict(kind='lantern_claim',tier=0,points=999,coins=500,premium=True)
        for t in (0,-1,None,True,8,'3'):
            with self.assertRaises(ValueError):server.act(s,dict(a,tier=t))
        server.act(s,dict(kind='sunrise',day=self.day))
        self.assertEqual(s['lantern']['points'],10)
        before=s['coins']
        server.act(s,a)
        self.assertEqual(s['coins'],before+10)
        with self.assertRaises(ValueError):server.act(s,a)
        s['daily']['roads']=12
        server.act(s,dict(kind='contract',task='roads',day=self.day))
        self.assertEqual(s['lantern']['points'],30)
        s['lantern']['points']=255
        for t in range(1,8):
            server.act(s,dict(a,tier=t))
            with self.assertRaises(ValueError):server.act(s,dict(a,tier=t))
        self.assertEqual(s['lantern']['claimed'],list(range(8)))
