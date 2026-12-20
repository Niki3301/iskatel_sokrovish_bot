"""Transactional hunting coverage: discover the den before the fight."""
import unittest
import rain_expedition as r
import wild86
import test_rain_expedition as tests

class Hunt(unittest.TestCase):
    setUp=tests.Expedition.setUp
    view=tests.Expedition.view
    act=tests.Expedition.act
    call=tests.Expedition.call
    go=tests.Expedition.go

    def trace(self,who):
        self.go(who,wild86.POINTS[1])
        with self.assertRaises(ValueError):self.call(who,'signal')
        for p in wild86.POINTS[:2]:
            self.go(who,p);self.call(who,'signal')

    def test_solo_must_rescue_and_shares_reward_ledger(self):
        with self.assertRaises(ValueError):self.act('x','start',mode='hunt_solo')
        self.go('x',wild86.START)
        self.act('x','start',mode='hunt_solo')
        self.trace('x')
        self.go('x',wild86.POINTS[2])
        for idx,(side,defense,_) in enumerate(wild86.ROUNDS):
            with self.assertRaises(ValueError):self.call('x','guard',value=defense)
            self.call('x','signal')
            self.call('x','valve',value=r.invert(side) if wild86.reverse(idx) else side)
            self.call('x','guard',value=defense)
        self.assertEqual(self.view('x')['kind'],'rescue')
        with self.assertRaises(ValueError):self.call('x','claim')
        self.go('x',wild86.POINTS[3]); self.call('x','signal');self.call('x','claim')
        self.assertEqual(self.s['x']['rain_exp77_awards'],['hunt86'])
        self.assertEqual(self.s['x']['coins'],20)
        with self.assertRaises(ValueError):self.call('x','claim')

    def test_role_station_and_partial_phase_survive_reopen(self):
        for who in ('a','b','c'):self.go(who,wild86.START)
        self.act('a','start',mode='hunt_team')
        self.assertIsNone(self.view('x'))
        for who,role in [('a','scout'),('b','mechanic'),('c','guard')]:
            self.call(who,'role',role=role)
        self.trace('a')
        self.go('a',wild86.TEAM_STATIONS['scout']);self.call('a','signal')
        self.go('b',wild86.TEAM_STATIONS['scout'])
        with self.assertRaises(ValueError):self.call('b','valve',value='left')
        self.go('b',wild86.TEAM_STATIONS['mechanic']);self.call('b','valve',value='left')
        self.online.pop('b')
        self.assertEqual(self.view('c')['ready'],['scout','mechanic'])
        self.assertFalse(self.view('c')['members'][1]['online'])
        self.go('c',wild86.TEAM_STATIONS['guard'])
        self.call('c','guard',value='block')
        self.assertEqual(self.view('c')['round'],0)
        self.assertEqual(self.view('c')['pressure'],1)
        self.call('a','signal');self.call('b','valve',value='left');self.call('c','guard',value='dodge')
        self.assertEqual(self.view('c')['round'],1)

    def test_first_reward_is_shared_between_modes(self):
        import storage
        self.s['a']['rain_exp77_awards']=['hunt86']
        with storage.database(self.db) as c:
            run=r.new('hunt_team',['a','b'],1)
            run.update(phase='done',stage=3,round=3)
            r.register(c,run,['a','b'],1)
        self.call('a','claim')
        self.assertEqual(self.s['a']['coins'],0)
        self.assertEqual(self.s['a']['rain_exp77_awards'],['hunt86'])
        self.call('b','claim')
        self.assertEqual(self.s['b']['coins'],20)

    def test_points_are_walkable_without_lowering_water(self):
        import raincity
        for p in (wild86.START,*wild86.POINTS,*wild86.TEAM_STATIONS.values()):
            self.assertIs(raincity.collision('cradle',*p[:2]),False,p)
