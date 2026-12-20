"""Private resolution tape, immutable revisions and replay ownership."""
import tempfile
from pathlib import Path
import unittest

import arena, replay89, storage, team88, vault

class Replay(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=self.root/'replay.db'

    def test_solo_started_not_visible_and_old_replay_immutable(self):
        with storage.database(self.db) as c:
            r=arena.new(['A','B'],'circle',1)
            arena.register(c,r,['a','b'])
            r.update(phase='battle',styles=['predator','guard'],pos=[[3,1],[4,1]],picks=['strike','brace'])
            arena.resolve(r,2);arena.save(c,r)
            self.assertEqual(replay89.list_for(c,'a',2),[])
            arena.finish(r,0,'Здоровье',3);arena.save(c,r);arena.save(c,r)
            self.assertIsNone(replay89.detail(c,'outsider',r['id'],3))
            self.assertEqual(replay89.detail(c,'b',r['id'],3)['tape'][0]['hp'],[36,33])
            self.assertEqual(len(replay89.list_for(c,'a',3)),1)
            self.assertEqual(replay89.list_for(c,'b',3)[0]['you'],1)
            self.assertEqual(c.execute('SELECT COUNT(*) FROM arena_replay89').fetchone()[0],1)
            self.assertIsNone(replay89.detail(c,'a',r['id'],replay89.KEEP+4))

    def test_team_original_acl_even_if_player_departed(self):
        with storage.database(self.db) as c:
            r=team88.new(['A','B','C','D'],1)
            r.update(replay_actors=list('abcd'),roles=['guard','striker','striker','striker'],
                     phase='battle',picks=[['cover',1],['strike',3],['strike',1],['strike',1]])
            team88.resolve(r,2)
            team88.finish(r,0,'Сдача',3);replay89.snapshot(c,r,'team')
        snap=self.root/'snapshot.db';vault.snapshot(self.db,snap)
        dst=self.root/'after.db';vault.restore(snap,dst)
        with storage.database(dst) as c:
            detail=replay89.detail(c,'d',r['id'],3)
        self.assertEqual(detail['tape'][0]['blocked'],[0,7,0,0])
        self.assertEqual(detail['tape'][0]['actions'][0],['cover',1])

    def test_rematch_has_separate_tape(self):
        people={'a':dict(id='a',name='A'),'b':dict(id='b',name='B')}
        with storage.database(self.db) as c:
            r=arena.new(['A','B'],'circle',1)
            arena.register(c,r,['a','b'])
            r.update(phase='battle',styles=['predator','guard'],pos=[[3,1],[4,1]],picks=['strike','brace'])
            arena.resolve(r,2);arena.finish(r,0,'Сдача',3);arena.save(c,r)
            for actor in people:
                m,_=arena.load(c,actor,4)
                arena.action(c,actor,people[actor],dict(kind='arena_rematch',match=m['id'],rev=m['rev']),people,4)
            m,_=arena.load(c,'a',4)
            self.assertEqual(m['tape'],[])
            self.assertNotEqual(m['id'],m['replay_id'])
            self.assertEqual(len(replay89.list_for(c,'a',4)),1)
