"""Tactical responses and branch-specific Instinct in authoritative field combat."""
import json,time,unittest
from unittest.mock import patch
import night,server,wild

class Patrol65(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s.update(x=-4,y=-2,first_night='flee')
        self.m=self.s['pack'][0]
        self.m.update(hp=200,max=200)
        self.now=time.time()

    def prepare(self,breed):
        self.m['breed']=breed
        night.prepare(self.s,self.m,self.now)

    def act(self,kind,delay=.5):
        self.now+=delay
        with patch('time.time',return_value=self.now):
            server.act(self.s,dict(kind='wild_'+kind,turn=self.m['turn'],foe=self.m['id']))

    def test_dodge_opens_counter_before_perfect_window(self):
        self.prepare(1)
        self.act('dodge')
        self.assertEqual(self.s['wild_hit']['read'],'dodge')
        self.assertFalse(self.s['wild_hit'].get('perfect',False))
        self.act('strike')
        self.assertTrue(self.s['wild_hit']['counter'])

    def test_block_web_rewards_energy_but_not_ordinary_dodge(self):
        self.prepare(2)
        self.act('block')
        self.assertEqual(self.s['energy'],98)
        self.assertEqual(self.s['wild_hit']['damage'],11)
        self.assertEqual(self.s['wild_hit']['read'],'block')
        self.prepare(2)
        self.act('dodge')
        self.assertEqual(self.s['energy'],89)
        self.assertNotIn('read',self.s['wild_hit'])

    def test_interrupt_stops_call_finished_call_reaches_nearby_only(self):
        self.prepare(7)
        near,far=self.s['pack'][1:3]
        near.update(x=-5,y=-4)
        far.update(x=50,y=50)
        self.act('strike')
        self.assertEqual(self.s['wild_hit']['read'],'interrupt')
        self.assertFalse(near.get('called',0))
        self.assertEqual(self.m['mode'],'stun')
        self.m.update(stun=0)
        self.prepare(7)
        night.hurt(self.s,self.m,10,0)
        self.assertEqual(near['called'],4)
        self.assertFalse(far.get('called',0))

    def test_feint_keeps_attack_until_real_dodge_and_reload(self):
        self.prepare(6)
        end=self.m['strike']
        self.act('block')
        self.assertEqual(self.s['wild_hit']['kind'],'baited')
        self.assertEqual(self.m['strike'],end)
        self.assertEqual(self.s['daily']['guard'],0)
        self.s=server.migrate(json.loads(json.dumps(self.s)));self.m=self.s['pack'][0]
        self.act('dodge',1)
        self.assertEqual(self.s['wild_hit']['read'],'dodge')
        self.assertEqual(self.s['daily']['guard'],1)
        self.assertEqual(self.m['mode'],'stun')

    def test_coward_retreats_multiple_steps_without_rally(self):
        self.m.update(breed=2,hp=20)
        ally=self.s['pack'][1]
        self.s['pack']=[self.m,ally]
        ally.update(x=-8,y=-2,hp=100,breed=5)
        self.s['wild_at']=0
        wild.advance(self.s,self.now)
        move=self.m['x'],self.m['y']
        self.assertEqual(self.m['withdraw_until'],self.m['beat']+2)
        self.assertFalse(ally.get('called',0))
        wild.advance(self.s,self.now+2)
        self.assertEqual(self.m['mode'],'flee')
        self.assertNotEqual(move,(self.m['x'],self.m['y']))

    def test_instinct_three_different_responses(self):
        for style,breed,action,expected in [('lord',2,'block','ward'),('anomaly',1,'dodge','echo'),('claw',1,'charge','pounce')]:
            with self.subTest(style=style):
                self.setUp();self.s.update(skills=[style],field_focus=100)
                self.prepare(breed);self.act('instinct')
                if action=='charge':self.act('windup')
                self.act(action,.65)
                self.assertEqual(self.s['wild_hit']['instinct_move'],expected)
                if style=='lord':self.assertEqual(self.s['energy'],100)
                if style=='anomaly':self.assertGreaterEqual(self.s['counter']['until']-self.now,5)
                if style=='claw':self.assertGreaterEqual(self.s['flurry']['count'],2)
