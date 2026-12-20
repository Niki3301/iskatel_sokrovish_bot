import tempfile
import unittest
from pathlib import Path

import arena, arena_rank, storage, season88

class RankedArena(unittest.TestCase):
    def setUp(self):
        assert not storage.URL
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'rank.db'
        self.people={k:dict(id=k,name=k.upper()) for k in ('a','b','c')}

    def act(self,t,kind,now=1,**kw):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            return arena.action(c,t,self.people[t],dict(kind='arena_'+kind,**kw),self.people,now)

    def view(self,t,now=1,present=True):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            return arena.view(c,t,{k:p for k,p in self.people.items() if k!=t} if present else {},now,self.people[t])

    def make(self,a='a',b='b',now=1):
        self.assertIsNone(self.act(a,'queue',now))
        m=self.act(b,'queue',now+1)
        self.assertEqual(m['phase'],'choose')
        return m

    def fake_result(self,a,b,time,turns=4,damage=12):
        # Exercise the persistence and scoring logic without relying on button timing.
        m=arena.new([a.upper(),b.upper()],'bridge',time)
        m.update(ranked=True,season=season88.current(time)['id'],turn=turns,total_damage=damage,attacks=[1,1],
                 worst=[None,[4,6,'strike',False]])
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            arena.register(c,m,(a,b))
            arena.finish(m,0,'Здоровье',time)
            arena_rank.record(c,m,time)
            arena_rank.record(c,m,time)
            arena.save(c,m)
        for t in (a,b):self.act(t,'dismiss',time,match=m['id'],rev=m['rev'])

    def test_queue_is_opt_in_live_and_survives_reload(self):
        self.assertIsNone(self.act('a','queue'))
        mine=self.view('a',2)
        self.assertEqual(mine['ranking']['ticket']['joined'],1)
        self.assertIsNone(mine['match'])
        self.assertIsNone(self.view('b',2)['match'])
        with self.assertRaises(ValueError):self.act('b','invite',2,board='circle',id='a')
        m=self.act('b','queue',3)
        self.assertTrue(m['ranked'])
        self.assertEqual(m['names'],['B','A'])
        self.assertEqual(self.view('a',4)['match']['id'],m['id'])
        self.assertIsNone(self.view('a',4)['ranking']['ticket'])
        with self.assertRaises(ValueError):self.act('a','unqueue',5)
        self.assertIsNone(self.view('c',5)['match'])

    def test_queue_cancel_and_expiry(self):
        self.act('a','queue',1)
        self.act('a','unqueue',10)
        self.assertIsNone(self.view('a',11)['ranking']['ticket'])
        self.act('a','queue',20)
        self.assertIsNone(self.view('a',220)['ranking']['ticket'])
        self.assertIsNone(self.act('b','queue',220))

    def test_timeout_unplayed_and_replay_stay_unrated(self):
        m=self.make()
        view=self.view('a',100)
        self.assertEqual(view['match']['reason'],'Время вышло')
        self.assertEqual(view['ranking']['games'],0)
        self.assertEqual(view['ranking']['history'][0]['counted'],0)
        self.assertEqual(len(self.view('a',101)['ranking']['history']),1)
        with self.assertRaises(ValueError):self.act('a','style',102,match=m['id'],rev=m['rev'],style='echo')

    def test_calibration_pair_cap_and_tactical_history(self):
        now=86400
        self.fake_result('a','b',now,turns=1)
        self.fake_result('a','b',now+1,damage=0)
        for n in range(3):self.fake_result('a','b',now+2+n)
        r=self.view('a',now+9)['ranking']
        self.assertIsNone(r['score'])
        self.assertEqual((r['games'],r['wins'],r['calibration']), (2,2,2))
        self.assertEqual([x['counted'] for x in r['history']],[0,1,1,0,0])
        self.assertIn('Лимит',r['history'][0]['note'])
        for day in (2,3,4):self.fake_result('a','b',day*86400)
        ra=self.view('a',4*86400+1)['ranking']
        rb=self.view('b',4*86400+1)['ranking']
        self.assertEqual(ra['games'],5)
        self.assertEqual(ra['calibration'],5)
        self.assertEqual(ra['score']+rb['score'],2000)
        self.assertEqual(ra['board'][0]['name'],'A')
        self.assertIn('Ход 4: получил 6 урона',rb['history'][0]['advice'])
        self.assertEqual(rb['history'][0]['opponent'],'A')
        self.assertNotIn('actor',rb['history'][0])

    def test_unranked_result_is_not_in_ladder(self):
        m=self.act('a','invite',id='b',board='yard')
        self.act('a','leave',match=m['id'],rev=m['rev'])
        r=self.view('a')['ranking']
        self.assertEqual(r['history'],[])
        self.assertFalse(r['games'])
