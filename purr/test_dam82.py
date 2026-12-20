import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import dam82
import server
import storage
import terrain
import vault
import test_realm


class HydraulicState(unittest.TestCase):
    def test_upgrades_v9_and_carries_world_state_through_backup(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(storage,'URL',None):
            path, backup, restored=(Path(temp)/name for name in ('old.db','backup.db','restored.db'))
            with storage.database(path) as c:
                c.execute('DROP TABLE dam_water')
                c.execute('PRAGMA user_version=9')
                c.execute('INSERT INTO players VALUES (?,?)',('hero',json.dumps({'x':25,'y':22})))
            with storage.database(path) as c:
                self.assertEqual(c.execute('PRAGMA user_version').fetchone(),(17,))
                self.assertEqual(dam82.revision(c),0)
                self.assertEqual(json.loads(c.execute('SELECT state FROM players').fetchone()[0]),dict(x=25,y=22))
                c.execute('INSERT INTO dam_water VALUES (1,1)')
            vault.snapshot(path,backup)
            vault.restore(backup,restored)
            with storage.database(restored) as c:
                self.assertEqual(dam82.revision(c),1)

    def test_step_and_analog_agree_no_relocation_on_open_ford(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(storage,'URL',None):
            with storage.database(Path(temp)/'dam.db') as c:
                s=server.migrate(dict(server.fresh(),x=44,y=22))
                with self.assertRaises(ValueError):
                    server.act(s,dict(kind='move',dx=1,dy=0),c)
                self.assertLess(terrain.glide(s,1000,0),500)
                self.assertEqual(s['x'],44)
                self.assertFalse(terrain.blocked('cradle',*dam82.BRIDGE))
                self.assertTrue(terrain.blocked('cradle',*dam82.FORD))
                c.execute('INSERT INTO dam_water VALUES (1,1)')
                server.act(s,dict(kind='move',dx=1,dy=0),c)
                server.act(s,dict(kind='move',dx=1000,dy=0,analog=True),c)
                self.assertEqual((s['x'],s['y']),dam82.FORD)
                self.assertEqual(server.migrate(json.loads(json.dumps(s)))['x'], dam82.FORD[0])


class LiveDam(unittest.TestCase):
    setUp=test_realm.LiveWorld.setUp
    player=test_realm.LiveWorld.player
    call=test_realm.LiveWorld.call

    def test_order_and_shared_revision_with_simultaneous_submit(self):
        a,b=[self.player(x=25,y=22,depot81={'found':True,'cargo':'delivered'}) for _ in range(2)]
        spectator=self.player(x=44,y=22)
        def set_point(cookie,p):
            token=cookie.split('=',1)[1]
            with server.db() as c:
                c.execute('BEGIN IMMEDIATE')
                s=json.loads(c.execute('SELECT state FROM players WHERE token=?',(token,)).fetchone()[0])
                s.update(x=p[0],y=p[1])
                c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),token))
        self.assertEqual(self.call(spectator,'/act',kind='move',dx=1,dy=0)[0],400)
        for t in (a,b):
            self.assertEqual(self.call(t,'/act',kind='dam82_accept')[0],200)
            self.assertEqual(self.call(t,'/act',kind='dam82_relay')[0],400)
            set_point(t,dam82.WINCH)
            self.assertEqual(self.call(t,'/act',kind='dam82_finish')[0],400)
            set_point(t,dam82.RELAY)
            self.assertEqual(self.call(t,'/act',kind='dam82_relay')[0],200)
            set_point(t,dam82.WINCH)
        with ThreadPoolExecutor(max_workers=3) as ex:
            results=list(ex.map(lambda t:self.call(t,'/act',kind='dam82_finish'),(a,a,b)))
        self.assertCountEqual([status for status,_,_ in results],[200,200,400])
        self.assertEqual(sum('для всех.' in r['events'][-1] and 'отремонтирована' in r['events'][-1] for n,r,_ in results if n==200),1)
        for t in (a,b):
            saved=self.call(t)[1]
            self.assertEqual((saved['coins'],saved['xp']),(20,24))
            self.assertEqual(saved['rain']['dam82'],dict(stage='done',revision=1,water='low'))
        seen=self.call(spectator,'/world')[1]['self_state']
        self.assertEqual(seen['rain']['dam82'],dict(stage='none',revision=1,water='low'))
        self.assertEqual((seen['coins'],seen['xp']),(0,0))
        status,walk,_=self.call(spectator,'/act',kind='move',dx=1,dy=0)
        self.assertEqual((status,walk['x']),(200,45))
