import unittest
import server

class EmberTests(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())

    def test_defense(self):
        s=self.s
        for iteration in range(2):
            server.act(s,dict(kind='ember_start'))
            e=s['embers']
            for n in range(8):
                move=dict(kind='ember_hit',run=e['run'],step=n,lane=e['lane'])
                self.assertIsNotNone(e['lane'])
                with self.assertRaises(ValueError):server.act(s,dict(move,lane=(move['lane']+1)%6))
                server.act(s,move)
                with self.assertRaises(ValueError):server.act(s,move)
            self.assertEqual((s['coins'],s['xp'],e['best'],e['lane']),(12,15,8,None))

    def test_leave_and_guard(self):
        s=self.s
        server.act(s,dict(kind='ember_start'))
        server.act(s,dict(kind='move',dx=1,dy=0))
        self.assertIsNone(s['embers']['lane'])
        s.update(x=-3,y=2,energy=40,hp=75)
        with self.assertRaises(ValueError):server.act(s,dict(kind='ember_start'))
        for _ in range(3):server.act(s,dict(kind='attack'))
        self.assertEqual((s['hp'],s['energy'],s['wolf'],s['streak']),(61,48,0,0))
