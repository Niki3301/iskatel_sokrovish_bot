import copy
import unittest
from collections import deque
from pathlib import Path

import raincity as rc
import server, terrain

def walk(start,goal,gate=False,avoid=()):
    found={start:None}
    pending=deque([start])
    while pending:
        x,y=pending.popleft()
        if (x,y)==goal:break
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in found or p in avoid or max(map(abs,p))>52 or terrain.blocked('cradle',*p,gate):continue
            found[p]=x,y;pending.append(p)
    if goal not in found:return []
    path=[goal]
    while found[path[-1]] is not None:path.append(found[path[-1]])
    return path[::-1]

def travel(s,p,avoid=()):
    path=walk((s['x'],s['y']),p,s['rain76']['gate'],avoid)
    if not path:raise AssertionError(p)
    for (x,y),(a,b) in zip(path,path[1:]):
        s=server.act(s,dict(kind='move',dx=a-x,dy=b-y))
    return s

def safe_move(m):
    f=rc.hazard(m)
    if m['lane'] not in f['tiles']:return 'counter' if m['charge'] else 'strike'
    if m['hero']>f['damage'] and (m['hp']<=7 or m['charge'] and m['hp']<=14):
        return 'counter' if m['charge'] else 'strike'
    if f['pattern']=='wide':return 'guard'
    if m['lane']>0 and m['lane']-1 not in f['tiles']:return 'left'
    if m['lane']<2 and m['lane']+1 not in f['tiles']:return 'right'
    return 'guard'

class RainCity(unittest.TestCase):
    def fresh(self):return server.migrate(server.fresh())

    def test_map_export_same_as_server(self):
        self.assertEqual(Path('ember/rain-map.js').read_text(),rc.export())
        for p,v in rc.GRID.items():
            self.assertEqual(terrain.blocked('cradle',*p),v in '#bgjv')
            self.assertEqual(terrain.blocked('cradle',*p,True),v in '#bjv')
            self.assertEqual(terrain.blocked('cradle',*p,True,True),v in '#bj')

    def test_two_walk_in_routes_no_quest_and_seamless_gate(self):
        s=self.fresh()
        start=(s['quest'],s['region'])
        first=travel(s,rc.WEST,avoid=(rc.NORTH,))
        self.assertEqual(first['rain76']['entries'],['Старая арка'])
        other=travel(self.fresh(),rc.NORTH,avoid=(rc.WEST,))
        self.assertEqual(other['rain76']['entries'],['Северная лестница'])
        first=travel(first,rc.LEVER)
        self.assertEqual((first['quest'],first['region']),start)
        self.assertFalse(first['rain76']['gate'])
        self.assertGreater(len(walk(rc.LEVER,(11,20))),3)
        first=server.act(first,dict(kind='rain_lever'))
        self.assertEqual(len(walk(rc.LEVER,(11,20),True)),3)
        first=travel(first,(11,20))
        self.assertIsNone(rc.quarter(first))
        first=travel(first,rc.SLUICE)
        self.assertEqual(rc.quarter(first),'market')
        migrated=server.migrate(copy.deepcopy(first))
        self.assertEqual((migrated['x'],migrated['y']),rc.SLUICE)
        self.assertTrue(migrated['rain76']['gate'])
        self.assertFalse(terrain.blocked('cradle',*rc.SLUICE,True))
        self.assertEqual((migrated['quest'],migrated['region']),start)

    def test_glide_does_not_cut_a_locked_wall(self):
        s=self.fresh();s.update(x=13,y=20)
        terrain.glide(s,-1000,0)
        self.assertEqual(s['x'],13)
        s['rain76']['gate']=True
        terrain.glide(s,-1000,0)
        self.assertEqual(s['x'],12)

    def test_landmarks_four_types_minis_and_storm_choice(self):
        s=travel(self.fresh(),rc.SITES['merchant'][:2])
        s=server.act(s,dict(kind='rain_merchant',op='talk'))
        s=travel(s,rc.SITES['cache'][:2])
        s=server.act(s,dict(kind='rain_cache'))
        self.assertTrue(s['rain76']['cache'])
        with self.assertRaises(ValueError):server.act(s,dict(kind='rain_cache'))
        s=travel(s,rc.FOES['storm'][:2])
        with self.assertRaises(ValueError):server.act(s,dict(kind='rain_engage',foe='storm'))
        city_foes=('scout','slinger','eel','smelter','siren','warden','storm')
        for key in city_foes:
            s=travel(s,rc.FOES[key][:2])
            hp=s['hp']
            before=s['coins']
            s=server.act(s,dict(kind='rain_engage',foe=key))
            with self.assertRaises(ValueError):server.act(s,dict(kind='move',dx=0,dy=-1))
            phases=set();warn=set()
            for _ in range(26):
                m=s['rain76']['run'];phases.add(m['phase']);warn.add(rc.pattern(m))
                a=dict(kind='rain_turn',run=m['id'],rev=m['rev'],move=safe_move(m))
                s=server.act(s,a)
                with self.assertRaises(ValueError):server.act(s,a)
                if s['rain76']['run']['result']:break
            m=s['rain76']['run']
            self.assertEqual(m['result'],'won',(key,m))
            self.assertEqual(s['hp'],hp)
            self.assertGreater(s['coins'],before)
            if key=='storm':self.assertEqual(phases,{1,2})
            self.assertGreaterEqual(len(warn),2)
            s=server.act(s,dict(kind='rain_leave',run=m['id'],rev=m['rev']))
            with self.assertRaises(ValueError):server.act(s,dict(kind='rain_engage',foe=key))
        self.assertEqual(tuple(s['rain76']['won']),city_foes)
        self.assertEqual(set(s['rain76']['quarters']),{'roof','market','forge'})
        s=server.act(s,dict(kind='rain_choice',value='drain'))
        self.assertEqual(s['rain76']['ending'],'drain')
        with self.assertRaises(ValueError):server.act(s,dict(kind='rain_choice',value='lanterns'))
        self.assertEqual(s['quest'],'new')
