import json
import unittest
import server,realm,wild,night,frontier,terrain

class Frontier(unittest.TestCase):
    def test_journey(self):
        for z in realm.ZONES:
            s=server.migrate(dict(server.fresh(),region=z))
            for x,y in frontier.STONES:
                s.update(x=x-int(x/11),y=y-int(y/11))
                server.act(s,dict(kind='move',dx=x-s['x'],dy=y-s['y']))
                self.assertEqual((s['x'],s['y']),(x,y))
                frontier.step(s)
            self.assertEqual(len(s['pack']),12)
            self.assertEqual((s['xp'],s['essence'],s['village']['supplies']),(32,2,8))
            s=server.migrate(json.loads(json.dumps(s)))
            self.assertEqual(len(server.checkpoint('test',s)['frontier']['lines']),4)
            self.assertTrue(all(not terrain.blocked(z,*p) for p in frontier.RANGERS))
            for i in range(25):wild.advance(s,s['wild_at']+2)
            self.assertTrue(all(max(abs(m['x']),abs(m['y']))<=12 for m in s['pack']))
    def test_boundaries(self):
        s=server.migrate(server.fresh());s.update(x=frontier.EDGE,y=0)
        with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=1,dy=0))
        s.update(x=11,y=4)
        with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=1,dy=0))
        self.assertEqual(s['remnants'],{})
    def test_mirror(self):
        s=server.migrate(server.fresh());night.begin(s)
        m=s['pack'][-1]
        server.act(s,dict(kind='wild_block',turn=0,foe=m['id']))
        self.assertEqual((s['energy'],s['wild_hit']['apparition']),(100,1))
        m.update(opener=False,stun=10)
        s['remnants']['cradle']=[0,1,2,3]
        frontier.echo(s,m,'wild_dodge',0)
        self.assertEqual(m['stun'],13)
