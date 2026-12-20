"""Season assignment is pinned at matchmaking, not settlement."""
import json
import tempfile
import unittest
from pathlib import Path

import arena, arena_rank, season88, storage, vault

class Seasons(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=self.root/'season.db'
        self.people={'a':dict(id='a',name='A'),'b':dict(id='b',name='B')}

    def test_ranked_game_crossing_cutover_and_retry(self):
        start=season88.ANCHOR+season88.PERIOD-5
        end=start+15
        old=season88.current(start)['id']
        current=season88.current(end)['id']
        self.assertNotEqual(old,current)
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            c.execute("INSERT INTO arena_rank_stats VALUES ('a','A',1400,10,7,0)")
            arena.action(c,'a',self.people['a'],{'kind':'arena_queue'},self.people,start)
            w=arena.action(c,'b',self.people['b'],{'kind':'arena_queue'},self.people,start+1)
            self.assertEqual(w['season'],old)
            m,i=arena.load(c,'b',end)
            m.update(turn=4,attacks=[1,1],total_damage=18)
            arena.finish(m,i,'Здоровье',end)
            arena_rank.record(c,m,end);arena_rank.record(c,m,end)
            new=arena_rank.view(c,'b',end)
            self.assertEqual((new['games'],new['board'],new['seasonHistory']),(0,[],[]))
            self.assertEqual(len(new['olderHistory']),1)
            self.assertEqual(new['olderHistory'][0]['season'],old)
            self.assertEqual(arena_rank.stat(c,'b',old)['games'],1)
            self.assertEqual(arena_rank.stat(c,'a')['score'],1400)
            self.assertEqual(arena_rank.view(c,'a',end)['badges'][0]['season'],None)

    def test_legacy_record_stays_visible_and_does_not_calibrate(self):
        now=season88.ANCHOR+100
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            m=arena.new(['A','B'],'circle',now)
            m.update(ranked=True,attacks=[1,1],total_damage=10,turn=3)
            arena.register(c,m,('a','b'))
            arena.finish(m,None,'Лимит ходов',now);arena_rank.record(c,m,now)
            r=arena_rank.view(c,'b',now)
            self.assertEqual(r['calibration'],0)
            self.assertIsNone(r['olderHistory'][0]['season'])
            self.assertEqual(arena_rank.stat(c,'b')['games'],1)

    def test_badges_and_old_stats_survive_snapshot(self):
        now=season88.ANCHOR+season88.PERIOD+100
        with storage.database(self.db) as c:
            c.execute("INSERT INTO arena_season_stats VALUES ('0','a','A',1100,5,5,0)")
        snap=self.root/'snap.db';vault.snapshot(self.db,snap)
        dst=self.root/'new.db';vault.restore(snap,dst)
        with storage.database(dst) as c:
            r=arena_rank.view(c,'a',now)
            self.assertEqual(r['games'],0)
            self.assertEqual(r['badges'],[dict(season='0',mark='◇ Коготь арены')])

    def test_exact_utc_cutover(self):
        end=season88.ANCHOR+season88.PERIOD
        self.assertEqual(season88.current(end-1)['end'],end)
        self.assertEqual(season88.current(end)['start'],end)
