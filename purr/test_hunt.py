import json
import unittest
import server, hunt, wild, terrain, realm

class NightHunt(unittest.TestCase):
    def setUp(self):
        self.s = server.migrate(server.fresh())
        self.s.update(x=-4,y=-2)
        self.start = dict(kind='hunt_start',serial=0)
        self.reward = dict(kind='hunt_reward',book='chapter',index=0)

    def test_existing_save(self):
        s=self.s
        del s['hunts']
        s['pack']=s['pack'][:5]
        s['pack'][0]['hp']=3
        migrated=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(migrated['pack'][:5],s['pack'])
        self.assertEqual(len(migrated['pack']),8)
        self.assertEqual(len(server.migrate(migrated)['pack']),8)

    def test_shelter_and_retreat(self):
        s=self.s
        s.update(x=0,y=0)
        with self.assertRaises(ValueError):server.act(s,self.start)
        s.update(x=-4,y=-2)
        patrol=[m['id'] for m in s['pack']]
        server.act(s,self.start)
        with self.assertRaises(ValueError):server.act(s,self.start)
        with self.assertRaises(ValueError):server.act(s,self.reward)
        server.act(s,dict(kind='hunt_stop',serial=1))
        self.assertEqual([m['id'] for m in s['pack']],patrol)
        with self.assertRaises(ValueError):server.act(s,self.start)

    def test_clear_and_replay(self):
        s=self.s
        starting=s['xp']
        server.act(s,self.start)
        s=server.migrate(json.loads(json.dumps(s)))
        for _ in range(60):
            if not s['hunts']['run']:break
            m=next(p for p in s['pack'] if p['hp'])
            m.update(x=-5,y=-2)
            s['timers'].clear()
            server.act(s,dict(kind='wild_assist',turn=m['turn'],foe=m['id']))
        self.assertEqual(s['hunts']['stats']['shades'],8)
        self.assertEqual(s['hunts']['stats']['clear'],1)
        self.assertEqual(s['xp']-starting,24)
        self.assertEqual(s['daily']['kills'],0)
        coins=s['coins']
        dust=s['bell']['dust']
        for book in ('chapter','medals'):
            a=dict(self.reward,book=book)
            server.act(s,a)
            with self.assertRaises(ValueError):server.act(s,a)
        self.assertEqual((s['coins'],s['bell']['dust']),(coins+15,dust+8))

    def test_region_waves(self):
        self.assertEqual(len(set(hunt.BOSSES)),len(realm.ZONES))
        for z in realm.ZONES:
            self.s.update(region=z)
            for x,y in wild.SPAWNS:
                self.assertFalse(terrain.blocked(z,x,y) or wild.safe(z,x,y))
            hunt.wave(self.s,dict(wave=3,rank=1),wild.pursuit(z,(-4,-2)))
            self.assertEqual(len({(m['x'],m['y']) for m in self.s['pack']}),3)
            self.assertTrue(self.s['pack'][-1]['elite'])
