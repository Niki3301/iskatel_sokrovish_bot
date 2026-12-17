"""Combat timing, migrations and wildlife on disposable profiles."""
import json,time,unittest
from unittest.mock import patch
import awakening,night,realm,server,wild,terrain

class Awakening(unittest.TestCase):
    def setUp(self):
        self.s=s=server.migrate(server.fresh())
        s.update(x=-4,y=-2,wild_at=0)
        self.m=m=s['pack'][0]
        m.update(hp=140,max=140)
        self.at=time.time()

    def hit(self,kind,delay=.45):
        self.at+=delay
        with patch('time.time',return_value=self.at):
            server.act(self.s,dict(kind='wild_'+kind,turn=self.m['turn'],foe=self.m['id'],charged=True,damage=9999))

    def test_migration(self):
        for z in realm.ZONES:
            s=server.migrate(dict(server.fresh(),region=z))
            s.update(x=8,y=0)
            server.act(s,dict(kind='move',dx=1,dy=0))
            self.assertEqual({m['breed'] for m in s['pack']},set(range(12)))
            for m in s['pack']:m.pop('breed')
            s['pack'][0].update(hp=1,turn=7)
            before=[(m['id'],m['hp'],m['turn']) for m in s['pack']]
            restored=server.migrate(json.loads(json.dumps(s)))
            self.assertEqual(before,[(m['id'],m['hp'],m['turn']) for m in restored['pack']])
            self.assertEqual(len({m['breed'] for m in restored['pack']}),12)

    def test_charge_window_and_replay(self):
        self.assertRaises(ValueError,self.hit,'charge')
        self.hit('windup')
        self.assertRaises(ValueError,self.hit,'charge',.2)
        self.hit('windup')
        self.hit('charge',.65)
        self.assertEqual((self.m['turn'],self.s['energy'],self.m['hp']),(1,86,112))
        self.assertEqual(self.m['mode'],'stun')
        self.assertTrue(self.s['wild_hit']['push'])
        self.m['x']=-5
        self.assertRaises(ValueError,self.hit,'charge')
        self.hit('windup')
        self.assertRaises(ValueError,self.hit,'charge',6)

    def test_finisher(self):
        self.assertRaises(ValueError,self.hit,'finish')
        self.m.update(hp=35)
        self.hit('finish')
        self.assertEqual((self.m['hp'],self.s['daily']['kills']),(0,1))
        self.assertRaises(ValueError,self.hit,'finish')

    def test_combo_and_wall(self):
        self.s['pack'][1].update(x=-6,y=-2)
        for n in range(1,6):
            self.hit('strike')
            self.assertEqual(self.s['wild_hit']['combo'],n)
        self.assertEqual(self.m['hp'],62)
        self.assertEqual((self.m['x'],self.m['mode']),(-5,'stun'))
        self.hit('strike',3)
        self.assertEqual(self.s['wild_hit']['combo'],1)

    def test_precision(self):
        for k in ('block','dodge'):
            self.m.update(mode='warn',strike=self.at+.65)
            self.hit(k)
            self.assertTrue(self.s['wild_hit']['perfect'])
            if k=='dodge':
                self.assertGreater(self.s['slow_until'],self.at)
                self.assertGreater(self.s['wild_at'],self.at+2)
            self.hit('strike')
            self.assertTrue(self.s['wild_hit']['counter'])
            self.hit('strike')
            self.assertFalse(self.s['wild_hit']['counter'])

    def test_automatic_limits(self):
        for key in ('opener','shade','elite'):
            self.m[key]=True
            self.assertFalse(awakening.auto_allowed(self.s,self.m))
            self.assertRaises(ValueError,wild.run,self.s,dict(kind='wild_auto',foe=self.m['id'],turn=self.m['turn']),{})
            del self.m[key]
        self.s['hp']=30
        self.assertRaises(ValueError,self.hit,'auto')
        self.s['hp']=100
        self.m.update(hp=4)
        self.hit('auto')
        self.assertEqual(self.s['daily']['kills'],1)

    def test_poison_web(self):
        for b in (3,2):
            self.m.update(breed=b)
            night.prepare(self.s,self.m,self.at)
            wild.advance(self.s,self.at+2)
            self.at+=2
        self.assertEqual(self.s['venom']['ticks'],2)
        night.prepare(self.s,self.m,self.at)
        self.hit('dodge')
        self.assertEqual(self.s['energy'],85)
        self.s.update(x=0,y=0)
        wild.advance(self.s,self.at+3)
        self.assertNotIn('venom',self.s)

    def test_rush_and_phase(self):
        s,m=self.s,self.m
        s['pack']=[m]
        m.update(breed=1,x=-7)
        wild.advance(s,10)
        self.assertEqual((m['x'],m['mode']),(-5,'rush'))
        m.update(x=-7,breed=5)
        s['heading']=[-1,0]
        wild.advance(s,12)
        self.assertEqual(m['mode'],'mist')
        wild.advance(s,14)
        self.assertEqual((m['x'],m['mode']),(-3,'phase'))

    def test_retreat_and_hunt(self):
        s,m=self.s,self.m
        prey=s['pack'][3]
        s['pack']=[m,prey]
        m.update(hp=12)
        wild.advance(s,10)
        self.assertEqual(m['mode'],'flee')
        self.assertEqual(wild.distance(s,m),2)
        s.update(x=0,y=0)
        m.update(x=-5,y=-2,called=0)
        prey.update(x=-6,y=-2,hp=4)
        wild.advance(s,12)
        self.assertEqual((prey['hp'],s['daily']['kills'],s['coins']),(0,0,0))

    def test_outpost_raid(self):
        import siege,hearth
        for zone in realm.ZONES:
            s=server.migrate(dict(server.fresh(),region=zone))
            s['village']['choices'][zone]=0
            s['watch'].update(serial=1,steps=54)
            siege.start(s)
            r=s['watch']['raid']
            self.assertEqual(tuple(r['point']),hearth.site(zone))
            for m in s['pack']:
                if m['id'] not in r['ids']:m.update(hp=0,respawn=float('inf'))
            self.assertRaises(ValueError,siege.reinforce,s,dict(serial=2))
            s['x'],s['y']=r['point']
            siege.reinforce(s,dict(serial=2))
            for _ in range(32):
                wild.advance(s,s['wild_at']+2)
                siege.check(s)
                if not s['watch']['raid']:break
            self.assertEqual(s['watch']['wins'],1,zone)
