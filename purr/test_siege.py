import server,wild,siege,unittest,json
class Siege(unittest.TestCase):
    def setUp(self):
        s=self.s=server.migrate(server.fresh())
        s['watch']['steps']=15
        s['pack'][0].update(x=-2,y=0)
        s['pack'][1].update(x=0,y=-2)
        siege.start(s)
    def test_supply(self):
        s=self.s;a=dict(kind='reinforce',serial=1)
        server.act(s,a)
        with self.assertRaises(ValueError):server.act(s,a)
        self.assertEqual(s['village']['supplies'],2)
        s=server.migrate(json.loads(json.dumps(s)))
        for i in range(8):wild.advance(s,s['wild_at']+2);siege.check(s)
        self.assertEqual((s['watch']['wins'],s['village']['supplies']),(1,6))
    def test_fall(self):
        s=self.s
        for i in range(8):wild.advance(s,s['wild_at']+2);siege.check(s)
        self.assertIsNone(s['watch']['raid'])
        self.assertEqual(s['renown']['cradle'],-1)
