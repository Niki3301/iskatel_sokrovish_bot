import unittest,json,time
from unittest.mock import patch
import server,realm,terrain,wayfarers,wild,night

class RoadTests(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.now=next(t for t in range(3600000,3610000,360) if 'merchant' in wayfarers.schedule('cradle',t)[1])
        clock=patch('time.time',side_effect=lambda:self.now)
        clock.start();self.addCleanup(clock.stop)
        self.s.update(coins=30,wild_at=self.now+500)

    def visit(self,k,op,**kwargs):
        s=self.s
        w=wayfarers.view(s,self.now)
        s['x'],s['y']=w['places'][k]
        a=dict(kind='journey',site=k,op=op,cycle=w['cycle'],region=s['region'])
        a.update(kwargs)
        return server.act(s,a)

    def test_walkable(self):
        for z in realm.ZONES:
            for x,y in list(wayfarers.PLACES.values())+list(wayfarers.STOPS):
                self.assertFalse(terrain.blocked(z,x,y),(z,x,y))
            for n in range(40):
                _,places=wayfarers.schedule(z,n*360)
                self.assertEqual(len(set(places.values())),len(places))

    def test_replay(self):
        self.visit('crate','smash',coins=900)
        self.assertEqual(self.s['coins'],34)
        self.s=server.migrate(json.loads(json.dumps(self.s)))
        self.assertRaises(ValueError,self.visit,'crate','smash')
        previous=self.now//360
        self.now+=360
        self.assertRaises(ValueError,self.visit,'crate','smash',cycle=previous)
        self.visit('crate','smash')
        self.assertEqual(self.s['coins'],38)
        self.assertNotIn('journey',self.s)
        self.assertIn('crate',server.checkpoint('test',self.s)['journey']['done'])

    def test_choices(self):
        self.visit('barrel','smash')
        self.visit('hamlet','restore')
        self.assertEqual(self.s['village']['supplies'],2)
        self.visit('cave','light')
        self.now+=360
        self.assertRaises(ValueError,self.visit,'cave','search')
        self.assertRaises(ValueError,self.visit,'hamlet','search')
        self.assertRaises(ValueError,self.visit,'visitor','help')
        self.visit('visitor','listen')
        self.visit('sky','collect')
        self.assertEqual(self.s['xp'],72)

    def test_trade(self):
        self.visit('merchant','buy')
        self.assertEqual(self.s['coins'],24)
        self.assertRaises(ValueError,self.visit,'merchant','sell')
        self.visit('smith','temper')
        self.assertEqual(self.s['village']['supplies'],4)
        self.assertRaises(ValueError,self.visit,'inn','meal')
        self.s.update(hp=30,energy=40)
        self.visit('inn','meal')
        self.assertEqual((self.s['hp'],self.s['energy'],self.s['coins']),(65,70,20))

    def test_restore_without_supplies_does_not_change_hamlet(self):
        s=self.s
        s['village']['supplies']=3
        self.assertRaises(ValueError,self.visit,'hamlet','restore')
        self.assertNotIn(s['region'],s['village'].get('rebuilt',[]))
        self.assertNotIn('hamlet',wayfarers.view(s,self.now)['done'])
        self.assertEqual(s['village']['supplies'],3)
        s['village']['supplies']=4
        self.visit('hamlet','restore')
        self.assertEqual(s['village']['rebuilt'].count(s['region']),1)
        self.assertEqual(s['village']['supplies'],0)
        self.assertIn('hamlet',wayfarers.view(s,self.now)['done'])

    def test_invalid_requests(self):
        s=self.s
        self.assertRaises(ValueError,server.act,s,dict(kind='journey',site='crate',op='smash',cycle=self.now//360,region='cradle'))
        self.assertRaises(ValueError,self.visit,'crate','buy')
        self.assertRaises(ValueError,self.visit,'crate','smash',region='forest')
        s['hp']=0
        self.assertRaises(ValueError,self.visit,'crate','smash')
        self.assertNotIn('visits',s)

    def test_guardian(self):
        self.visit('den','wake')
        s=self.s
        m,=[a for a in s['pack'] if 'guardian' in a]
        self.assertEqual(wild.distance(s,m),1)
        self.assertEqual(len(s['pack']),8)
        self.assertTrue(m['elite'])
        self.assertRaises(ValueError,self.visit,'den','wake')
        s['power']=100
        for n in range(8):
            if not m['hp']:break
            self.now+=.55
            server.act(s,dict(kind='wild_strike',foe=m['id'],turn=m['turn']))
        self.assertEqual(m['hp'],0)
        self.assertEqual(s['village']['supplies'],7)

    def test_night(self):
        self.now=24*60*2400
        m=wild.spawn(0,6)
        self.assertTrue(m['nocturnal'])
        self.assertIn('Сумрак',m['name'])
        self.now+=60*12
        self.assertNotIn('nocturnal',wild.spawn(0,6))
