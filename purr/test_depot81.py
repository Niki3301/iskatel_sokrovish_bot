import unittest
from collections import deque
import depot81
import raincity
import server
import terrain


class DepotTest(unittest.TestCase):
    def test_two_subroutes_and_blocked_warehouse(self):
        def path(start,end,ok):
            queue=deque([start]);seen={start}
            while queue:
                x,y=queue.popleft()
                if (x,y)==end:return True
                for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if (a,b) not in seen and depot81.inside(a,b) and ok(b) and not terrain.blocked('cradle',a,b):
                        seen.add((a,b));queue.append((a,b))
            return False
        self.assertFalse(terrain.blocked('cradle',*depot81.GATE))
        self.assertFalse(terrain.blocked('cradle',*depot81.ENTRANCE))
        self.assertTrue(terrain.blocked('cradle',34,22))
        self.assertTrue(path(depot81.ENTRANCE,(38,22),lambda y:y<=22))
        self.assertTrue(path(depot81.ENTRANCE,(38,22),lambda y:y>=20))

    def test_carrier_needs_victory_and_returns_once(self):
        s=server.migrate(server.fresh())
        s.update(x=39,y=23)
        with self.assertRaises(ValueError):server.act(s,{'kind':'depot81_take'})
        s.update(x=38,y=22)
        server.act(s,{'kind':'rain_engage','foe':'railhound'})
        m=s['rain76']['run']
        self.assertEqual(raincity.hazard(m)['tiles'],[1,2])
        for move in ('guard','guard','counter','guard','guard','counter','guard','guard','counter'):
            server.act(s,{'kind':'rain_turn','run':m['id'],'rev':m['rev'],'move':move})
        self.assertEqual(m['result'],'won')
        server.act(s,{'kind':'rain_leave','run':m['id'],'rev':m['rev']})
        s.update(x=39,y=23)
        server.act(s,{'kind':'depot81_take'})
        with self.assertRaises(ValueError):server.act(s,{'kind':'depot81_deliver'})
        s.update(x=25,y=22)
        before=s['coins']
        server.act(s,{'kind':'depot81_deliver'})
        self.assertEqual(s['coins'],before+16)
        with self.assertRaises(ValueError):server.act(s,{'kind':'depot81_deliver'})
        self.assertEqual(s['coins'],before+16)
        self.assertEqual(server.migrate(s)['depot81']['cargo'],'delivered')
