import copy
from collections import deque
from itertools import product
from pathlib import Path
import tempfile
import unittest

import dojo, storage, trials89 as t

def solution(run):
    q=deque([(run,())])
    seen=set()
    while q:
        r,path=q.popleft()
        key=tuple(r[k] for k in ('rev','hp','enemy_hp','charge','player','rival'))
        if key in seen:continue
        seen.add(key)
        if r['result']=='win':return path
        if r['result']:continue
        f=dojo.forecast(r)
        for move,_,_ in dojo.move_list(r):
            if dojo.allowed(r,move,f):
                nxt=copy.deepcopy(r)
                dojo.turn(nxt,move)
                q.append((nxt,(*path,move)))
    return None

class Trials(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db=Path(tmp.name)/'trials.db'
        self.s={'a':dict(name='A',weapon='Коготь глубин',coins=900,rating=1600),
                'b':dict(name='B',weapon=None,coins=0,rating=1000)}
    def act(self,actor,kind,now=400000,**kw):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            t.action(c,actor,self.s[actor],dict(kind='trial89_'+kind,**kw),now)
            return t.view(c,actor,self.s[actor],now)
    def turn(self,actor,move,now=400000):
        r=self.s[actor]['trial89_run']
        return self.act(actor,'turn',now,run=r['id'],rev=r['rev'],action=move)

    def test_equal_weekly_start_and_distinct_private_runs(self):
        a,b=[self.act(k,'start',mode='weekly')['run'] for k in 'ab']
        self.assertNotEqual(a.pop('id'),b.pop('id'))
        self.assertEqual(a,b)
        path=solution(a)
        for move in path:out=self.turn('a',move)
        self.assertEqual(out['personal']['turns'],len(path))
        self.assertEqual(out['leaders'][0]['name'],'A')
        self.assertEqual(self.s['b']['trial89_run']['rev'],0)
        self.assertEqual((self.s['a']['coins'],self.s['a']['rating']), (900,1600))

    def test_same_code_no_weekly_effect_and_expiry(self):
        cfg=dict(map='bridge',rival='mentor',style='guard',limit=12)
        a=self.act('a','publish',**cfg)
        again=self.act('a','publish',**cfg)
        self.assertEqual(a['codes'],again['codes'])
        code=a['codes'][0]['id']
        r=self.act('b','start',mode='code',code=code)['run']
        self.assertEqual((r['settings'],r['bounds']),(cfg,(1,5)))
        path=solution(r)
        for move in path:out=self.turn('b',move)
        self.assertIsNone(out['personal'])
        self.assertEqual(out['leaders'],[])
        with self.assertRaises(ValueError):self.act('b','start',now=400000+t.KEEP,mode='code',code=code)

    def test_week_boundary_pins_previous_attempt(self):
        now=t.window(400000)['end']-1
        w=self.act('a','start',now,mode='weekly')
        for move in solution(w['run']):result=self.turn('a',move,now+2)
        self.assertIsNone(result['personal'])
        self.assertEqual(result['leaders'],[])
        with storage.database(self.db) as c:
            self.assertEqual(c.execute('SELECT week FROM trial89_results').fetchone()[0],w['week']['id'])

    def test_illegal_configuration_and_all_presets_winnable(self):
        with self.assertRaises(ValueError):self.act('a','publish',map='ring',rival='mentor',style='guard',limit=1)
        for m,r,s in product(t.MAPS,t.RIVALS,dojo.STYLES):
            with self.subTest(map=m,rival=r,style=s):
                self.assertIsNotNone(solution(t.setup(dict(map=m,rival=r,style=s,limit=12),'code')))

    def test_only_better_weekly_result_replaces_current(self):
        r=self.act('a','start',mode='weekly')
        path=solution(r['run'])
        week=r['week']['id']
        with storage.database(self.db) as c:
            c.execute("INSERT INTO trial89_results VALUES (?,'a','A',18,10)",(week,))
        for move in path:out=self.turn('a',move)
        best=out['personal']
        self.assertEqual(best['turns'],len(path))
        with storage.database(self.db) as c:
            c.execute("UPDATE trial89_results SET turns=1,hp=36 WHERE actor='a' AND week=?",(week,))
        retry=self.act('a','start',mode='weekly')
        for move in solution(retry['run']):out=self.turn('a',move)
        self.assertEqual(out['personal'],dict(turns=1,hp=36))
        run=out['run']
        with self.assertRaises(ValueError):self.act('a','turn',run=run['id'],rev=run['rev']-1,action=path[-1])
        self.assertEqual(self.act('b','publish',map='ring',rival='mentor',style='guard',limit=12)['leaders'][0]['turns'],1)
