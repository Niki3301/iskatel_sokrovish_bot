import json
import tempfile
import unittest
from pathlib import Path

import rain_expedition as r
import server, storage

class Expedition(unittest.TestCase):
    def setUp(self):
        assert not storage.URL
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'exp.db'
        self.s={k:server.migrate(dict(server.fresh(),name=k,region='cradle',x=24,y=22)) for k in ('a','b','c','x')}
        self.online={k:dict(id=v['public_id'],region='cradle') for k,v in self.s.items()}
        with storage.database(self.db) as c:
            c.execute("INSERT INTO fellowships VALUES ('p',NULL,0,'[]')")
            for k,v in self.s.items():c.execute('INSERT INTO players VALUES (?,?)',(k,json.dumps(v)))
            for i,k in enumerate(('a','b','c')):c.execute('INSERT INTO fellowship_members VALUES (?,?,?)',(k,'p',i))

    def view(self,k,now=1):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            return r.view(c,k,self.s[k],self.online,now)['run']

    def act(self,k,kind,now=1,**kw):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            r.action(c,k,self.s[k],dict(kind='exp_'+kind,**kw),self.online,now)

    def call(self,k,kind,**kw):
        m=self.view(k)
        self.act(k,kind,run=m['id'],rev=m['rev'],**kw)

    def go(self,k,point):
        self.s[k].update(x=point[0],y=point[1])

    def setup_team(self,mode):
        self.act('a','start',mode=mode)
        for k,role in [('a','scout'),('b','mechanic'),('c','guard')]:self.call(k,'role',role=role)

    def test_hard_three_roles_partial_rounds_durable_and_claim_once(self):
        self.setup_team('hard')
        self.assertIsNone(self.view('x'))
        first=self.view('a')
        self.assertEqual(first['point'][:2],r.PLANS['hard'][0][2][:2])
        with self.assertRaises(ValueError):self.call('a','signal')
        for seat,kind,value in [('a','signal',None),('c','valve','right'),('b','valve','left')]:
            self.go(seat,self.view(seat)['point'])
            self.call(seat,kind,value=value)
        for k in ('a','b','c'):self.go(k,self.view(k)['point'])
        before=self.view('b')
        with self.assertRaises(ValueError):self.call('b','valve',value='left')
        self.call('a','signal')
        self.call('b','valve',value='right')
        del self.online['b']
        self.assertEqual(self.view('c')['ready'],['scout','mechanic'])
        self.assertFalse(self.view('c')['members'][1]['online'])
        self.online['b']=dict(region='cradle')
        self.call('c','guard',value='dodge')
        self.assertEqual(self.view('a')['round'],1)
        with self.assertRaises(ValueError):self.act('b','valve',run=before['id'],rev=before['rev'],value='left')
        self.call('a','signal');self.call('b','valve',value='left');self.call('c','guard',value='block')
        self.assertEqual(self.view('a')['round'],1) # hard round 2 reverses the valve
        self.assertEqual(self.view('a')['pressure'],1)
        self.call('a','signal');self.call('b','valve',value='right');self.call('c','guard',value='block')
        self.call('a','signal');self.call('b','valve',value='left');self.call('c','guard',value='dodge')
        self.assertEqual(self.view('a')['phase'],'done')
        self.call('a','claim')
        self.assertEqual(self.s['a']['coins'],23)
        with self.assertRaises(ValueError):self.call('a','claim')
        self.call('a','leave')
        self.assertEqual(self.view('b')['phase'],'done')
        self.call('b','claim');self.call('c','claim')
        self.assertEqual([self.s[k]['xp'] for k in ('a','b','c')],[32]*3)

    def test_solo_independent_even_while_in_fellowship(self):
        self.act('b','start',mode='solo')
        self.assertIsNone(self.view('a'))
        self.assertEqual(self.view('b')['point'][:2],r.PLANS['solo'][0][2][:2])
        self.assertNotEqual(r.PLANS['solo'][0][2],r.PLANS['team'][0][2])
        self.go('b',self.view('b')['point']);self.call('b','signal')
        self.go('b',self.view('b')['point']);self.call('b','valve',value='right')
        self.go('b',self.view('b')['point'])
        for side,guard in r.TICKS['solo']:
            self.call('b','signal');self.call('b','valve',value=side);self.call('b','guard',value=guard)
        self.call('b','claim')
        self.assertEqual(self.s['b']['xp'],16)

    def test_capacity_expiration_and_two_distinct_jobs(self):
        with storage.database(self.db) as c:c.execute("DELETE FROM fellowship_members WHERE actor='c'")
        self.act('a','start',mode='team')
        self.call('a','role',role='scout')
        with self.assertRaises(ValueError):self.call('b','role',role='scout')
        self.call('b','role',role='mechanic')
        self.go('a',self.view('a')['point']);self.call('a','signal')
        self.go('b',self.view('b')['point']);self.call('b','valve',value='left')
        self.assertEqual(self.view('a')['doer'],0)
        self.assertIsNone(self.view('b',r.TTL+2))
        self.assertIsNone(self.view('a',r.TTL+2))
