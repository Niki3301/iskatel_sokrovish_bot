import json,unittest
from pathlib import Path
import continent,realm,server,terrain,wild,raincity

class Continent(unittest.TestCase):
    def test_client_matches_server(self):
        self.assertEqual((Path(__file__).parent/'ember/shores.js').read_text(),continent.export())
        self.assertEqual(len(set(tuple(g.values()) for g in continent.MAPS.values())),12)
        for z,g in continent.MAPS.items():
            for p,k in g.items():
                city=raincity.tile(z,*p)
                self.assertEqual(terrain.blocked(z,*p),k in continent.BLOCK if city is None else city in '#bgjv')
            self.assertTrue(all(not terrain.blocked(z,*p) for p in wild.SCOUTS))
            self.assertEqual(sum(k in 'hsf' for k in g.values()),8)

    def test_bridge_and_river(self):
        for z,g in continent.MAPS.items():
            x=min(i for (i,j),k in g.items() if not j and k=='=')
            s=server.migrate(dict(server.fresh(),region=z,x=x-1,y=0))
            for _ in range(3):server.act(s,dict(kind='move',dx=1,dy=0))
            self.assertEqual(s['x'],x+2)
            x=min(i for (i,j),k in g.items() if j==4 and k=='r')
            s.update(x=x-1,y=4)
            if terrain.blocked(z,x-1,4):continue
            with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=1,dy=0))
            terrain.glide(s,1000,0)
            self.assertEqual(s['x'],x-1)
            self.assertLess(s['sx'],500)

    def test_house_and_chart(self):
        s=server.migrate(dict(server.fresh(),x=33,y=-1))
        v=s['village']['supplies']
        for dy in (-1,-1,1,-1):server.act(s,dict(kind='move',dx=0,dy=dy))
        self.assertEqual(s['village']['supplies'],v+3)
        self.assertEqual(len(s['pack']),38)
        self.assertEqual(s['chart']['cradle']['found'],[[33,-3]])
        s2=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(s2['chart'],s['chart'])
        for i in range(10):wild.advance(s2,s2['wild_at']+2)
        self.assertFalse(any(terrain.blocked('cradle',m['x'],m['y']) for m in s2['pack']))

    def test_hidden_cache(self):
        s=server.migrate(dict(server.fresh(),x=-36,y=0))
        v=s['bell']['dust']
        for dx in (-1,1,-1):server.act(s,dict(kind='move',dx=dx,dy=0))
        self.assertEqual(s['bell']['dust'],v+12)
        self.assertEqual(s['xp'],10)
        with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=0,dy=1))
