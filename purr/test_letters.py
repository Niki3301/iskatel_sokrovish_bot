import json
import unittest
from unittest.mock import patch
import server,realm,hearth,letters,terrain,wild

class Letters(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())

    def act(self,op,**kwargs):
        s=self.s
        a=dict(kind='village',op=op,rev=s['village']['rev'],zone=s['region'],**kwargs)
        server.act(s,a)
        with self.assertRaises(ValueError):server.act(s,a)

    def test_routes(self):
        for side in (0,1):
            self.setUp()
            s=self.s
            for i,z in enumerate(realm.ZONES):
                x,y=hearth.site(z)
                s.update(region=z,x=x,y=y)
                self.act('discover',choice=side)
                self.assertEqual(letters.view(s)['line'],letters.MAIL[i][side])
                with self.assertRaises(ValueError):self.act('read')
                x,y=letters.spot(i)
                self.assertFalse(terrain.blocked(z,x,y))
                s.update(x=x,y=y)
                self.act('read')
                with self.assertRaises(ValueError):self.act('deliver',dest='bee')
                s.update(x=0,y=0)
                self.act('deliver',dest='bee' if i%2 else 'home')
                with self.assertRaises(ValueError):self.act('deliver',dest='home')
            self.assertEqual(len(hearth.view(s)['delivered']),12)
            self.assertEqual(letters.view(s)['shield'],3)
            self.assertEqual(letters.view(s)['garden'],3)

    def test_carry_reload_and_migration(self):
        s=self.s;v=s['village']
        del v['letters'],v['rescueAt']
        s.update(x=4,y=-4)
        server.migrate(s)
        with self.assertRaises(ValueError):self.act('read')
        v['choices']['cradle']=1
        self.act('read')
        self.s=s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(letters.view(s)['stage'],'carry')
        s.update(x=0,y=0)
        s['village']['trip']={'end':9999999999}
        with self.assertRaises(ValueError):self.act('deliver',dest='bee')
        with self.assertRaises(ValueError):self.act('deliver',dest='bad')
        v=s['village'];v['levels']['farm']=1;v['field']=100
        with patch('hearth.time.time',return_value=1900):
            self.act('deliver',dest='home')
        self.assertEqual(v['supplies'],4+2+3)
        self.assertEqual(hearth.yield_now(v,2800),2)

    def test_rescue(self):
        s=self.s
        s.update(x=-4,y=-2,wild_at=0,hp=1)
        s['village']['letters']['cradle']='bee'
        s['pack'][0]['x']=-6
        for now in (10,12,14):wild.advance(s,now)
        self.assertEqual(s['hp'],10)
        self.assertEqual(s['wild_hit']['kind'],'rescue')
        self.assertFalse(letters.rescue(s,99,15))
        s['hunts']['run']={'wave':1}
        self.assertFalse(letters.rescue(s,99,200))
        s['hunts']['run']=None
        self.assertTrue(letters.rescue(s,99,200))
