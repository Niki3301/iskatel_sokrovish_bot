import os, unittest
from unittest.mock import patch
import server

class Campaign(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())

    def act(self,kind,**args):
        server.act(self.s,dict(kind=kind,**args))

    def go(self,x,y):
        import terrain
        queue=[(self.s['x'],self.s['y'],[])]
        seen=set()
        for u,v,steps in queue:
            if (u,v)==(x,y):
                for dx,dy in steps:self.act('move',dx=dx,dy=dy)
                return
            if (u,v) in seen:continue
            seen.add((u,v))
            for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
                if max(abs(u+i),abs(v+j))<=8 and not terrain.blocked(self.s['region'],u+i,v+j):
                    queue.append((u+i,v+j,steps+[(i,j)]))
        self.fail((x,y))

    def fight(self,x,y,enemy,guard=None):
        for _ in range(60):
            if not self.s[enemy]:return
            if not self.s['hp']:self.act('return_home')
            self.go(x,y)
            if guard:self.act(guard)
            self.act('attack',target=enemy)
        self.fail(enemy)

    def travel(self,region):
        self.go(8,0)
        self.act('travel' if region=='forest' else region+'_travel')
        self.assertEqual(self.s['region'],region)

    def test_campaign(self):
        self.go(2,1)
        self.act('choice',value='help')
        self.act('hunt')
        self.fight(-3,2,'wolf','guard')
        self.go(0,0)
        self.act('craft')
        self.fight(5,-3,'boar')
        self.go(2,1)
        self.act('hunt')
        self.travel('forest')
        self.go(-4,-3)
        self.act('sage')
        self.fight(6,4,'boss','boss_guard')
        self.travel('valley')
        self.fight(3,2,'valley_beast')
        self.travel('city')
        self.go(2,1)
        self.act('city_quest')
        self.go(-3,2)
        self.act('city_delivery')
        self.travel('ash')
        self.go(5,3)
        with self.assertRaises(ValueError):self.act('attack',target='ash_boss')
        self.fight(4,2,'ash_guardian','ash_guard')
        self.fight(5,3,'ash_boss','ash_boss_guard')
        for region in ['ice','ruins','under','exile','forbidden','ancient','ascended']:
            self.travel(region)
            if region=='exile':
                self.go(2,1)
                self.act('faction',value='wardens')
            else:self.fight(5,3,region+'_boss',region+'_guard')
        self.assertTrue(self.s['ascended_reward'])
        self.assertEqual(self.s['boss_kills'],8)
        self.go(0,0)
        self.act('daily_claim')
        with self.assertRaises(ValueError):self.act('daily_claim')
        self.act('replay_boss')
        self.assertEqual(self.s['ascended_turn'],0)
        self.assertEqual(self.s['ascended_boss'],600)

    def test_checkpoint(self):
        with patch.object(server,'SAVE_KEY',os.urandom(32)):
            copy=server.checkpoint('a',self.s)['checkpoint']
            self.assertEqual(server.recover('a',copy),self.s)
            with self.assertRaises(ValueError):server.recover('b',copy)
            copy[0]+=' '
            with self.assertRaises(ValueError):server.recover('a',copy)

    def test_daily(self):
        self.s['daily']=dict(day=-1,kills=10,claimed=True)
        self.assertEqual(server.migrate(self.s)['daily']['kills'],0)
