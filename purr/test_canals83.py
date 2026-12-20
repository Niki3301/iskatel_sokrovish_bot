import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import canals83 as c83
import dam82
import raincity
import server
import storage
import terrain


class LowerCanals(unittest.TestCase):
    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db=Path(directory.name)/'test.db'
        context=patch.object(storage,'URL',None)
        context.start();self.addCleanup(context.stop)
    def test_map_paths_open_and_optional_boss(self):
        for low in (False,True):
            for source in (dam82.FAR_BANK,c83.NORTH):
                visited={source};queue=[source]
                for x,y in queue:
                    for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                        if p in visited or p==c83.BOSS or not (42<=p[0]<=51 and 7<=p[1]<=22):
                            continue
                        if not terrain.blocked('cradle',*p,water_low=low):
                            visited.add(p);queue.append(p)
                self.assertTrue({c83.MARKET,c83.ENTRY,c83.STREET,c83.ROOF,c83.NORTH,dam82.FAR_BANK}<=visited)
                self.assertEqual(c83.TUNNEL in visited,low)
    def test_three_distinct_boss_openings_and_rewards(self):
        with storage.database(self.db) as c:
            s=server.migrate(dict(server.fresh(),x=46,y=9))
            def act(kind,**opts):return server.act(s,dict(kind=kind,**opts),c)
            def engage(approach,practice=False):
                act('rain_engage',foe=c83.KEY,approach=approach,practice=practice)
                return s['rain76']['run']
            def turn(kind,move=None):
                m=s['rain76']['run']
                return act(kind,run=m['id'],rev=m['rev'],move=move)
            for route in ('roof','tunnel',[],None):
                with self.assertRaises(ValueError):engage(route)
            front=engage('front')
            self.assertEqual((raincity.hazard(front)['pattern'],front['lane'],front['hp']),('surge',1,58))
            turn('rain_leave')
            s.update(x=49,y=10)
            with self.assertRaises(ValueError):act('canal83_track',step=1)
            for step,(x,y) in enumerate(c83.TRAIL):
                s.update(x=x,y=y);act('canal83_track',step=step)
                with self.assertRaises(ValueError):act('canal83_track',step=step)
            s.update(x=46,y=9)
            roof=engage('roof')
            self.assertEqual((raincity.hazard(roof)['pattern'],roof['lane'],roof['hp']),('open',0,58))
            turn('rain_leave')
            c.execute('INSERT INTO dam_water VALUES (1,1)')
            with self.assertRaises(ValueError):engage('tunnel')
            s.update(x=43,y=12)
            act('move',dx=0,dy=-1)
            self.assertTrue(c83.state(s)['tunnel'])
            s.update(x=46,y=9)
            tunnel=engage('tunnel')
            self.assertEqual((raincity.hazard(tunnel)['pattern'],tunnel['lane'],tunnel['hp']),('wide',1,42))
            for route in ('tunnel','front','roof'):
                m=tunnel if route=='tunnel' else engage(route,True)
                while not m['result']:
                    f=raincity.hazard(m)
                    move=('strike' if not f['tiles'] and f['pattern']!='shell' else
                          'counter' if m['charge'] and m['lane'] not in f['tiles'] else
                          'guard' if m['lane'] in f['tiles'] else 'strike')
                    turn('rain_turn',move)
                self.assertEqual(m['result'],'won')
                turn('rain_leave')
                self.assertEqual((s['coins'],s['xp']),(22,32))
            self.assertEqual(s['rain76']['won'],[c83.KEY])
    def test_water_changes_price_without_resetting_stock(self):
        with storage.database(self.db) as c:
            a,b=(server.migrate(dict(server.fresh(),x=49,y=9,coins=30)) for _ in range(2))
            self.assertEqual(c83.view(a,0)['price'],12)
            server.act(a,dict(kind='canal83_trade',price=12),c)
            c.execute('INSERT INTO dam_water VALUES (1,1)')
            self.assertEqual(c83.view(b,1)['price'],8)
            for s,price in ((a,8),(b,12),(b,'8')):
                with self.assertRaises(ValueError):server.act(s,dict(kind='canal83_trade',price=price),c)
            server.act(b,dict(kind='canal83_trade',price=8),c)
            self.assertEqual((a['coins'],b['coins']),(18,22))
            self.assertEqual(b['inventory'].count(c83.STOCK),1)
            saved=server.migrate(json.loads(json.dumps(b)))
            self.assertTrue(c83.state(saved)['bought'])

    def test_old_hero_on_future_tunnel_is_moved_only_at_high_water(self):
        for rev in (0,1):
            s=server.migrate(dict(server.fresh(),x=c83.TUNNEL[0],y=c83.TUNNEL[1]),rev)
            self.assertEqual((s['x'],s['y'])==c83.TUNNEL,bool(rev))
            self.assertFalse(terrain.blocked('cradle',s['x'],s['y'],water_low=bool(rev)))
            self.assertFalse(c83.state(s)['tunnel'])
