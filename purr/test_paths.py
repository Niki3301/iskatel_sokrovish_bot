import unittest
import realm,server,terrain,wild,frontier

class Navigation(unittest.TestCase):
    def test_map_connected(self):
        for z,cells in terrain.walls.items():
            queue=[(0,0)]
            seen=set(queue)
            for x,y in queue:
                for i,j in wild.DIRECTIONS:
                    p=x+i,y+j
                    if max(map(abs,p))<=frontier.EDGE and p not in cells and p not in seen:
                        seen.add(p)
                        queue.append(p)
            self.assertEqual(len(seen)+len(cells),(2*frontier.EDGE+1)**2,z)
            self.assertGreaterEqual(len(seen),4*1849,z)
            goals=set(wild.SPAWNS)|{(-6,1),(-5,-5),(8,0),(-8,0),(0,8)}
            goals.update((n['x'],n['y']) for n in realm.PEOPLE if n['zone']==z)
            self.assertTrue(goals<=seen,z)

    def test_legacy_and_walls(self):
        for z in realm.ZONES:
            s=server.migrate(dict(server.fresh(),region=z))
            s.update(x=-7,y=-7)
            s['pack'][0].update(x=6,y=-7,mode='warn',strike=22)
            server.migrate(s)
            self.assertEqual(abs(s['x']+7)+abs(s['y']+7),1)
            self.assertEqual(s['pack'][0]['strike'],0)
            s.update(x=-7,y=-6)
            with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=0,dy=-1))
            self.assertEqual((s['x'],s['y']),(-7,-6))
            for n in range(80):
                wild.advance(s,s['wild_at']+2)
                self.assertFalse(any(terrain.blocked(z,m['x'],m['y']) for m in s['pack']))
        self.assertEqual(wild.pursuit('city',(-2,4))[-2,6],4)
