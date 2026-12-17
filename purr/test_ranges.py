import json,time,unittest
import ranges,server,realm,terrain,wild,siege

class Ranges(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
    def enter(self):
        s=self.s
        s.update(x=12,y=0)
        server.act(s,dict(kind='move',dx=1,dy=0))
        return s
    def test_sites(self):
        self.assertEqual(len(set(ranges.SPOTS)),20)
        self.assertEqual(len({k[0] for k in ranges.KINDS}),20)
        for z in realm.ZONES:
            self.assertFalse(terrain.walls[z].intersection(ranges.SPOTS+ranges.CACHES))
        s=self.enter()
        self.assertEqual(len(s['pack']),32)
        s=server.migrate(json.loads(json.dumps(s)))
        for _ in range(20):wild.advance(s,s['wild_at']+2)
        for m in s['pack'][12:]:
            self.assertTrue(ranges.inside(m,m['x'],m['y']))
        self.assertEqual(sum(m.get('elite',False) for m in s['pack']),4)
    def test_cache(self):
        s=self.enter()
        s.update(x=17,y=18)
        d=s['bell']['dust']
        for dx in [1,-1,1]:
            server.act(s,dict(kind='move',dx=dx,dy=0))
            s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(s['bell']['dust'],d+5)
    def test_assist_and_replay(self):
        s=self.enter()
        m=s['pack'][12]
        s.update(x=m['x'],y=m['y']-1,power=500)
        m.update(hp=1)
        a=dict(kind='wild_assist',foe=m['id'],turn=m['turn'])
        with self.assertRaises(ValueError):server.act(s,a)
        a.update(kind='wild_spare')
        d=s['bell']['dust']
        server.act(s,a)
        self.assertEqual(s['bell']['dust'],d+3)
        with self.assertRaises(ValueError):server.act(s,a)
        self.assertEqual(s['hunts']['tracks'],[0])
        s.update(x=0,y=0)
        wild.advance(s,time.time()+90)
        self.assertEqual(s['pack'][12]['species'],0)
        self.assertNotEqual(s['pack'][12]['id'],m['id'])
    def test_combo(self):
        s=self.s
        for n in range(1,101):
            dmg=ranges.chain(s,{},11,n)
            self.assertEqual(dmg,11+2*sum(n>=k for k in ranges.TIERS))
        self.assertEqual(ranges.chain(s,{},11,109),11)
        self.assertEqual(s['hunts']['stats']['chain'],100)
        self.assertEqual(ranges.chain(s,{},0,110),0)
        self.assertEqual(s['hunts']['chain']['count'],1)
    def test_raid_and_pack(self):
        s=self.enter()
        s['watch'].update(wins=4,steps=55)
        siege.start(s)
        ids=s['watch']['raid']['ids']
        self.assertEqual(len(ids),4)
        self.assertFalse(set(ids)&{m['id'] for m in s['pack'][12:]})
        s.update(x=0,y=-17)
        m=s['pack'][12]
        ranges.sense(s,m,2,False,False)
        self.assertTrue(m['revealed'])
        self.assertEqual([bool(i.get('called')) for i in s['pack'][12:]],[True]*5+[False]*15)
