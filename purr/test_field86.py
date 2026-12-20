import copy
import unittest
from unittest.mock import patch
import field86 as f
import raincity
import server

class FieldBosses(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())

    def go(self,p):
        self.s.update(x=p[0],y=p[1],region='cradle')

    def start(self,boss,kit):
        self.go(f.BOSSES[boss][1])
        with patch.object(f,'randbelow',return_value=0):
            f.action(self.s,dict(kind='field86_start',boss=boss,kit=kit))
        return self.s['field86']['run']

    def step(self,r,key,move=True):
        if move:self.go(next(p for k,p,_ in f.options(r) if k==key))
        f.action(self.s,dict(kind='field86_step',ticket=r['id'],rev=r['rev'],step=key))

    def test_all_route_marks_walkable(self):
        points=[x[1] for x in f.BOSSES.values()]+[p for row in f.FORKS for p in row]+list(f.SHORTCUTS)
        for p in points+[f.LURE,*f.SHUTTERS,f.SHELTER,f.CORE,f.LOOKOUT]:
            self.assertIs(raincity.collision('cradle',*p[:2]),False,p)

    def test_hunter_tracks_without_second_watch_and_cannot_double_pay(self):
        for repeat in range(2):
            r=self.start('runner','hunter')
            with self.assertRaises(ValueError):self.step(r,'watch',move=False)
            self.step(r,'watch');self.step(r,'left')
            self.assertEqual(r['phase'],'cut')
            self.step(r,'left') # wrong fork
            self.assertEqual((r['phase'],r['n']),('watch',1))
            self.step(r,'watch');self.step(r,'right');self.step(r,'tag')
            self.assertEqual(self.s['coins'],18)
            f.action(self.s,dict(kind='field86_leave',ticket=r['id'],rev=r['rev']))
        self.assertEqual(self.s['field86']['won'],['runner'])

    def test_scout_shorter_positions_and_wrong_fork_reset(self):
        r=self.start('runner','scout')
        self.step(r,'watch')
        self.assertEqual(f.options(r)[0][1],f.SHORTCUTS[0])
        self.step(r,'left');self.step(r,'watch');self.step(r,'left')
        self.assertEqual((r['n'],r['phase']),(0,'watch'))

    def test_caravan_extra_intercept_but_can_guard_on_spot(self):
        self.assertEqual(f.marks(dict(kit='caravan')),3)
        r=self.start('stone','caravan')
        self.step(r,'lure');self.step(r,'west')
        self.assertEqual(f.options(r)[0][1],f.CORE)
        hit=dict(kind='field86_step',ticket=r['id'],rev=r['rev'],step='core')
        with self.assertRaises(ValueError):f.action(self.s,hit)
        self.step(r,'cover')
        with self.assertRaises(ValueError):f.action(self.s,hit)
        self.step(r,'core')
        self.assertEqual(r['phase'],'done')
        self.assertEqual(self.s['xp'],30)

    def test_hunter_needs_both_stone_shutters(self):
        r=self.start('stone','hunter')
        self.step(r,'lure');self.step(r,'west')
        self.assertEqual(r['phase'],'lure')
        self.step(r,'lure');self.step(r,'east');self.step(r,'cover');self.step(r,'core')
        self.assertEqual(r['phase'],'done')

    def test_scout_stone_finish_requires_lookout_and_survives_reload(self):
        r=self.start('stone','scout')
        self.step(r,'lure');self.step(r,'west');self.step(r,'cover');self.step(r,'core')
        self.assertEqual(r['phase'],'report')
        self.assertEqual(self.s['coins'],0)
        self.s=copy.deepcopy(self.s)
        r=self.s['field86']['run'];self.step(r,'report')
        self.assertEqual(self.s['coins'],22)
