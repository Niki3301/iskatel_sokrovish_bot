import tempfile
import unittest
from pathlib import Path
import arena, storage, team88 as team

class Team(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=Path(tmp.name)/'team.db'
        self.online={x:dict(id=x,name=x) for x in 'abcd'}

    def view(self,t,now=1):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            return team.view(c,t,now,self.online)

    def act(self,t,op,now=1,**kw):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            team.action(c,t,{},dict(kind='team88_'+op,**kw),now,self.online)
            return team.view(c,t,now,self.online)

    def step(self,t,op,now=1,**kw):
        r=self.view(t,now)['match']
        return self.act(t,op,now,match=r['id'],rev=r['rev'],**kw)

    def lobby(self):
        for t in 'abc':
            self.assertIsNone(self.act(t,'queue')['match'])
        self.assertIsNotNone(self.act('d','queue')['match'])

    def battle(self):
        self.lobby()
        for t in 'abcd':self.step(t,'role',role='guard' if t=='a' else 'striker')

    def test_queue_and_seat_are_separate_from_1v1(self):
        self.act('a','queue')
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            with self.assertRaises(ValueError):arena.action(c,'a',self.online['a'],{'kind':'arena_queue'},self.online,1)
            with self.assertRaises(ValueError):arena.action(c,'b',self.online['b'],{'kind':'arena_invite','id':'a','board':'yard'},self.online,1)
        self.act('a','unqueue')
        self.assertIsNone(self.view('a')['ticket'])

    def test_strikes_simultaneous_and_protection_private(self):
        self.battle()
        self.step('a','turn',move='cover')
        self.assertEqual(self.view('a')['match']['mine'],['cover',1])
        self.assertIsNone(self.view('b')['match']['mine'])
        self.assertTrue(self.view('b')['match']['members'][0]['ready'])
        self.assertNotIn('picks',self.view('c')['match'])
        with self.assertRaises(ValueError):self.step('b','turn',move='strike',target=0)
        self.step('b','turn',move='strike',target=3)
        self.step('c','turn',move='strike',target=1)
        final=self.step('d','turn',move='strike',target=1)['match']
        self.assertEqual(final['last'],dict(turn=1,hits=[0,6,0,9],blocked=[0,7,0,0]))
        self.assertEqual([x['hp'] for x in final['members']],[28,22,28,19])
        with storage.database(self.db) as c:
            self.assertEqual(c.execute('SELECT count(*) FROM arena_rank_games').fetchone()[0],0)

    def test_swap_increases_same_flank_strike(self):
        self.battle()
        self.step('a','turn',move='swap')
        self.step('b','turn',move='strike',target=2)
        self.step('c','turn',move='brace')
        r=self.step('d','turn',move='brace')['match']
        self.assertEqual([x['lane'] for x in r['members']],[1,0,0,1])
        self.assertEqual(r['last']['hits'][2],5)

    def test_timeouts_can_close_match_without_rating(self):
        self.battle()
        r=self.view('c',1+team.TURN)['match']
        self.assertEqual((r['phase'],r['win']),('ended',None))
        self.assertEqual(r['reason'],'Все пропустили ход')
        self.step('c','dismiss',now=1+team.TURN)
        self.assertIsNone(self.view('c',1+team.TURN)['match'])
        self.assertEqual(self.view('d',2+team.TURN)['match']['phase'],'ended')

    def test_requires_four_online(self):
        self.online.pop('d')
        for t in 'abcd':self.assertIsNone(self.act(t,'queue')['match'])
        self.online['d']={'id':'d','name':'d'}
        self.assertIsNotNone(self.view('a')['match'])
