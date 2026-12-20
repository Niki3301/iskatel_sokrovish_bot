import copy
import tempfile
import unittest
from pathlib import Path

import arena, storage

def fighter(board='circle', styles=None):
    m=arena.new(['Свет','Тень'],board,0)
    m.update(phase='battle',styles=styles or ['predator','guard'],until=30)
    return m

class Geometry(unittest.TestCase):
    def test_distinct_geometry(self):
        for board,north,dash in [('circle',True,True),('bridge',False,True),('yard',True,False)]:
            m=fighter(board);m['pos']=[[2,1],[5,1]] if board!='yard' else [[1,1],[5,1]]
            self.assertEqual(arena.allowed(m,0,'north'),north)
            self.assertEqual(arena.allowed(m,0,'pounce'),dash)
    def test_movement_tie(self):
        m=fighter();m.update(pos=[[2,1],[4,1]],picks=['east','west'])
        arena.resolve(m,1)
        self.assertEqual(m['pos'],[[2,1],[4,1]])
    def test_three_styles_counter(self):
        m=fighter();m.update(pos=[[1,1],[4,1]],picks=['pounce','parry'])
        arena.resolve(m,1)
        self.assertEqual(m['hp'],[36,36])
        self.assertEqual(m['charge'],[False,True])
        self.assertEqual(m['last']['counters'],['перехват',None])
        m.update(charge=[True,True],picks=['rake','riposte'])
        arena.resolve(m,2)
        self.assertEqual(m['hp'],[27,24])
        self.assertEqual(m['charge'],[False,False])
        m=fighter(styles=['echo','guard']);m.update(pos=[[3,1],[4,1]],picks=['decoy','strike'])
        arena.resolve(m,2)
        self.assertEqual(m['charge'],[True,False])
        m['picks']=['ambush','brace']
        arena.resolve(m,3)
        self.assertEqual(m['pos'][0],[5,1])
        self.assertEqual(m['hp'],[36,31])
    def test_simultaneous_knockout(self):
        m=fighter();m.update(pos=[[2,1],[3,1]],hp=[6,6],picks=['strike','strike'])
        arena.resolve(m,1)
        self.assertEqual((m['phase'],m['winner'],m['hp']),('ended',None,[0,0]))
    def test_equal_rules_under_seat_swap(self):
        for board in arena.BOARDS:
            for a,b in [('strike','bash'),('rake','parry'),('pounce','riposte')]:
                m=fighter(board);m.update(pos=[[3,0],[4,0]],charge=[True,True],picks=[a,b])
                r=copy.deepcopy(m)
                for k in ('pos','hp','charge','picks','styles'):r[k].reverse()
                arena.resolve(m,1);arena.resolve(r,1)
                for k in ('pos','hp','charge'):
                    self.assertEqual(m[k],r[k][::-1],(k,board,a,b))

class Lifecycle(unittest.TestCase):
    def test_durable_invite_timeout_rematch_and_isolation(self):
        self.assertFalse(storage.URL)
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'arena.db'
            src={'name':'Свет','power':9876,'xp':456}
            peer={'b':dict(id='seen',name='Тень')}
            def act(t,kind,now=0,**kw):
                with storage.database(db) as c:
                    c.execute('BEGIN IMMEDIATE')
                    return arena.action(c,t,src,dict(kind='arena_'+kind,**kw),peer,now)
            def get(t,now):
                with storage.database(db) as c:
                    c.execute('BEGIN IMMEDIATE')
                    return arena.view(c,t,{},now)['match']
            def ref(m):
                return dict(match=m['id'],rev=m['rev'])
            m=act('a','invite',board='circle',id='seen')
            self.assertEqual(m['hp'],[36,36])
            self.assertIsNone(get('c',0))
            with self.assertRaises(ValueError):act('a','accept',**ref(m))
            m=act('b','accept',**ref(m))
            act('a','style',style='predator',**ref(m))
            self.assertIsNone(get('b',0)['styles'])
            m=act('b','style',style='guard',**ref(m))
            act('a','turn',move='pounce',**ref(m))
            snapshot=get('b',5)
            self.assertTrue(snapshot['opponent_ready'])
            self.assertIsNone(snapshot['my_pick'])
            self.assertIsNone(snapshot['last'])
            with self.assertRaises(ValueError):act('a','turn',move='brace',**ref(m))
            m=act('b','turn',move='parry',**ref(m))
            self.assertEqual(m['last']['actions'],['pounce','parry'])
            act('a','turn',move='strike',now=10,**ref(m))
            ended=get('b',31)
            self.assertEqual((ended['winner'],ended['reason']),(0,'Время вышло'))
            self.assertIsNone(ended['my_pick'])
            act('a','rematch',now=33,**ref(ended))
            nxt=act('b','rematch',now=33,**ref(ended))
            self.assertEqual((nxt['phase'],nxt['turn'],nxt['hp'],nxt['my_style']),('choose',0,[36,36],None))
            with self.assertRaises(ValueError):act('a','style',now=33,style='echo',**ref(ended))
            self.assertEqual(src,{'name':'Свет','power':9876,'xp':456})
    def test_invite_expires(self):
        with tempfile.TemporaryDirectory() as tmp,storage.database(Path(tmp)/'arena.db') as c:
            c.execute('BEGIN IMMEDIATE')
            arena.action(c,'a',{'name':'Свет'},dict(kind='arena_invite',board='bridge',id='seen'),
                         {'b':dict(id='seen',name='Тень')},0)
            m=arena.view(c,'b',{},arena.LOBBY+1)['match']
            self.assertEqual((m['phase'],m['reason']),('ended','Приглашение истекло'))
