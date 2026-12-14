import unittest
import server

class Trail(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s.update(x=-3,y=2)
    def step(self,kind,**args):
        return server.act(self.s,dict(kind=kind,**args))
    def test_trust(self):
        s=self.s
        with self.assertRaises(ValueError):self.step('rescue')
        s.update(x=2,y=1)
        self.step('choice',value='help')
        with self.assertRaises(ValueError):self.step('rescue')
        s.update(x=-3,y=2)
        self.step('rescue')
        with self.assertRaises(ValueError):self.step('rescue')
        with self.assertRaises(ValueError):self.step('attack',target='wolf')
        s.update(x=2,y=1)
        self.step('hunt')
        with self.assertRaises(ValueError):self.step('satchel')
        s.update(x=5,y=-3)
        with self.assertRaises(ValueError):self.step('guide')
        s.update(x=1,y=3)
        self.step('scent')
        s.update(x=5,y=-3)
        self.step('guide')
        self.assertEqual((s['loot'],s['daily']['kills'],s['power']),([],0,0))
        s.update(x=2,y=1)
        self.step('satchel')
        with self.assertRaises(ValueError):self.step('satchel')
        self.assertEqual((s['xp'],s['coins'],s['hunt'],s['trail']),(66,12,'done','returned'))
        s.update(x=0,y=0)
        self.step('patrol')
        self.assertEqual((s['wolf'],s['boar']),(0,60))
    def test_cover(self):
        s=self.s
        s.update(inventory=['Лечебная трава'])
        self.step('attack')
        self.step('rescue')
        self.assertEqual(s['mercy'],1)
        s.update(x=5,y=-3,hp=100)
        for expected in [88,76,72]:
            self.step('attack',target='boar')
            self.assertEqual(s['hp'],expected)
