import unittest,time
import server,realm,night,wild

class Night(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.m=self.s['pack'][-1]

    def click(self,m,kind):
        self.s['timers'].pop('wild',None)
        server.act(self.s,dict(kind='wild_'+kind,turn=m['turn'],foe=m['id']))

    def test_only_new(self):
        self.assertNotIn('first_night',self.s)
        night.begin(self.s)
        self.assertRaises(ValueError,self.click,self.m,'assist')
        server.act(self.s,dict(kind='move',dx=1,dy=0))
        self.assertEqual(self.s['first_night'],'flee')
        self.assertFalse(any(m.get('opener') for m in self.s['pack']))
        self.assertEqual(self.s['daily']['kills'],0)

    def test_intro(self):
        night.begin(self.s)
        now=time.time()
        wild.advance(self.s,now+5)
        self.assertLess(self.s['hp'],100)
        self.click(self.m,'strike')
        self.click(self.m,'strike')
        self.click(self.m,'spare')
        self.assertEqual(self.s['first_night'],'spare')
        self.assertTrue(self.s['ties']['0'])
        self.assertRaises(ValueError,self.click,self.m,'spare')

    def test_third_hit(self):
        self.s.update(x=-4,y=-2)
        m=self.s['pack'][0]
        m.update(hp=70,max=70)
        for i in range(3):self.click(m,'strike')
        self.assertEqual(m['hp'],28)
        self.assertEqual(self.s['wild_hit']['combo'],3)

    def test_no_auto_finish(self):
        self.s.update(x=-4,y=-2,power=100)
        m=self.s['pack'][0]
        self.click(m,'assist')
        self.assertEqual(m['hp'],13)
        self.assertRaises(ValueError,self.click,m,'assist')
        self.assertEqual(self.s['daily']['kills'],0)

    def test_sweep(self):
        self.s.update(x=-4,y=-2)
        m,n,far=self.s['pack'][:3]
        n.update(x=-4,y=-3,hp=3)
        self.click(m,'sweep')
        self.assertEqual((self.s['energy'],m['hp'],n['hp'],far['hp']),(82,10,1,38))
        self.assertRaises(ValueError,self.click,m,'sweep')

    def test_leader(self):
        s=self.s
        for m in s['pack'][:3]:wild.settle(s,m,'kill',time.time())
        alpha,=[m for m in s['pack'] if m.get('elite')]
        for pattern in ['ram','howl','rip']:
            night.prepare(s,alpha,time.time())
            self.assertEqual(alpha['pattern'],pattern)
        wild.settle(s,alpha,'spare',time.time())
        self.assertEqual((s['bell']['dust'],s['pursuit']),(46,0))

    def test_danger(self):
        s=self.s
        m,boar,hound=s['pack'][:3]
        m.update(x=hound['x']-1,y=hound['y'])
        night.prepare(s,boar,10)
        night.prepare(s,hound,10)
        self.assertGreater(night.hurt(s,boar,10,0),night.hurt(s,hound,10,0))
        self.assertEqual(m['called'],4)
        s['pursuit']=9
        self.assertGreater(night.threat(s),0)
        server.act(s,dict(kind='rest'))
        self.assertEqual(night.threat(s),0)
