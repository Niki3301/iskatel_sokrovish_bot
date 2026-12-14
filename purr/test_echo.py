import unittest,server
class Song(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s.update(region='forest',x=6,y=4,sage='active')
    def send(self,k,**a):
        e=self.s['echo'] or {}
        server.act(self.s,dict(kind=k,id=e.get('id'),revision=e.get('revision'),**a))
    def solve(self,mode):
        self.send('echo_start')
        e=self.s['echo']
        self.assertEqual(len(e['song']),4 if self.s['companion'] else 5)
        with self.assertRaises(ValueError):self.send('echo_pact',oath=mode)
        self.send('echo_play',note=(e['song'][0]+1)%3)
        self.assertEqual(e['step'],0)
        for n in e['song']:self.send('echo_play',note=n)
        self.send('echo_pact',oath=mode)
        with self.assertRaises(ValueError):self.send('echo_pact',oath=mode)
    def test_roots(self):
        s=self.s
        s['companion']=True
        self.solve('roots')
        self.assertFalse(s['loot'] or s['boss_kills'] or s['daily']['kills'])
        s.update(x=8,y=0)
        self.send('valley_travel')
        with self.assertRaises(ValueError):self.send('valley_pass')
        s.update(x=3,y=2)
        self.send('valley_pass')
        with self.assertRaises(ValueError):self.send('valley_pass')
        self.assertFalse(s['loot'] or s['daily']['kills'])
        s.update(x=8,y=0)
        self.send('city_travel')
        self.assertEqual(s['region'],'city')
    def test_bell(self):
        self.solve('bell')
        self.s.update(region='valley',x=3,y=2)
        with self.assertRaises(ValueError):self.send('valley_pass')
        self.s['turns']['valley_beast']=2
        self.assertEqual(server.realm.extra_damage(self.s,'valley_beast'),2)
    def test_strike(self):
        self.send('echo_start')
        self.send('attack',target='boss')
        self.assertIsNone(self.s['echo'])
        with self.assertRaises(ValueError):self.send('echo_start')
