import tempfile
from pathlib import Path
import unittest

import arena, spectate89 as w, storage

class Watch(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=Path(tmp.name)/'watch.db'

    def duel(self,c):
        m=arena.new(['A','B'],'circle',1)
        arena.register(c,m,['a','b'])
        m.update(phase='battle',styles=['predator','guard'],pos=[[3,1],[4,1]],picks=['strike','brace'])
        return m

    def test_both_consent_and_no_current_state_in_view(self):
        with storage.database(self.db) as c:
            m=self.duel(c)
            w.consent(m,0,True);arena.save(c,m)
            self.assertIsNone(m.get('watch_code'))
            w.consent(m,1,True);arena.save(c,m)
            code=m['watch_code']
            arena.resolve(m,11);arena.save(c,m)
            early=w.view(c,code,30)
            self.assertEqual(early['tape'],[])
            self.assertFalse(early['ended'])
            self.assertEqual(set(early),{'delay','names','stage','board','tape','ended'})
            m['picks']=['pounce',None]
            arena.save(c,m)
            later=w.view(c,code,31)
            self.assertEqual(len(later['tape']),1)
            self.assertEqual(later['tape'][0]['actions'],['strike','brace'])
            self.assertNotIn('picks',later)
            w.consent(m,0,False);arena.save(c,m)
            self.assertIsNone(w.view(c,code,32))
            w.consent(m,0,True);arena.save(c,m)
            self.assertNotEqual(code,m['watch_code'])

    def test_result_delays_and_code_survives_dismiss(self):
        with storage.database(self.db) as c:
            m=self.duel(c)
            w.consent(m,0,True);w.consent(m,1,True);code=m['watch_code']
            arena.resolve(m,11)
            arena.finish(m,0,'Сдача',12);arena.save(c,m)
            for actor in ('a','b'):
                arena.action(c,actor,{},dict(kind='arena_dismiss',match=m['id'],rev=m['rev']),{},13)
            early=w.view(c,code,31)
            self.assertEqual(len(early['tape']),1)
            self.assertNotIn('reason',early)
            self.assertNotIn('win',early)
            later=w.view(c,code,32)
            self.assertTrue(later['ended'])
            self.assertEqual(later['win'],0)
            self.assertIsNone(w.view(c,code,12+w.TAIL))

    def test_ranked_and_pre_invite_are_never_shareable(self):
        with storage.database(self.db) as c:
            m=self.duel(c)
            m['ranked']=True
            with self.assertRaises(ValueError):w.consent(m,0,True)
            m['ranked']=False;m['phase']='invite'
            with self.assertRaises(ValueError):w.consent(m,0,True)
            self.assertIsNone(w.menu(m,0))
            self.assertIsNone(w.view(c,'bad code',1))
