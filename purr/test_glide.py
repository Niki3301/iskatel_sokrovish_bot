import unittest,server,terrain,json

class Analog(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
    def move(self,x,y):
        return server.act(self.s,dict(kind='move',analog=True,dx=x,dy=y))
    def test_fraction(self):
        self.move(280,-340)
        s=server.migrate(json.loads(json.dumps(self.s)))
        self.assertEqual((s['sx'],s['sy'],s['x'],s['y']),(280,-340,0,0))
        self.assertEqual(s['watch']['steps'],0)
        self.move(500,-500)
        self.assertEqual((self.s['x'],self.s['y']),(1,-1))
        self.assertEqual(self.s['watch']['steps'],1)
        server.act(self.s,dict(kind='move',dx=-1,dy=0))
        self.assertEqual((self.s['sx'],self.s['sy']),(0,0))
    def test_limits(self):
        for x,y in [(0,0),(800,800),(-1001,0),(True,1),('5',0),(1.2,0)]:
            with self.assertRaises(ValueError):self.move(x,y)
    def test_barriers(self):
        for zone,walls in terrain.walls.items():
            for x,y in walls:
                if (x-1,y) in walls or abs(x-1)>21:continue
                s=dict(x=x-1,y=y,region=zone)
                terrain.glide(s,1000,0)
                self.assertEqual(s['x'],x-1)
                self.assertEqual(terrain.glide(s,1000,0),0)
