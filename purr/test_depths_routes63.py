"""Authored travel topology and complete round trip via normal server game actions."""
from collections import deque
import json
import unittest
import depths, hearth, realm, server

def trace(road,start,goal,avoid=()):
    paths={start:[]};q=deque([start])
    while q:
        x,y=q.popleft()
        if (x,y)==goal:return paths[x,y]
        for i,(dx,dy) in enumerate(depths.DIRECTIONS):
            p=x+dx,y+dy
            if p in road and p not in paths and p not in avoid:
                paths[p]=paths[x,y]+[i];q.append(p)
    return None

class AuthoredDepths(unittest.TestCase):
    def make(self):
        s=server.migrate(server.fresh())
        s.update(first_night='flee')
        s['x'],s['y']=hearth.site('cradle')
        s['village']['choices']['cradle']=0
        return s

    def test_map_graphs_and_dry_alternates(self):
        for z in realm.ZONES:
            graphs=[]
            for level in range(3):
                road,items,marks=depths.authored_layout(z,level)
                graphs.append(road)
                self.assertTrue(set(items)|set(marks)<=road)
                for target in road:
                    self.assertIsNotNone(trace(road,(1,1),target))
                avoid={p for p,k in items.items() if k=='rock'}|{p for p,k in marks.items() if k=='rapid'}
                for target in [(15,15),*(p for p,k in marks.items() if k!='rapid')]:
                    self.assertIsNotNone(trace(road,(1,1),target,avoid))
            self.assertEqual(len({frozenset(road) for road in graphs}),3)

    def test_fresh_layout_keeps_progress_while_legacy_unchanged(self):
        legacy=self.make()
        legacy['village']['maps']={'cradle':dict(level=0,pos=[1,1],revision=0,used=[],route=1)}
        expected=depths.view(legacy)
        self.assertEqual(expected,depths.view(server.migrate(json.loads(json.dumps(legacy)))))
        self.assertIsNone(expected['hint'])
        self.assertIs(depths.scene_layout(legacy['village']['maps']['cradle'],'cradle',0)[0],depths.layout('cradle',0)[0])
        s=self.make()
        start=depths.view(s)
        self.assertIn('Северный обход',start['hint'])
        self.assertIn([1,2,'floor'],start['tiles'])
        self.assertIn([2,1,'wall'],start['tiles'])
        def step(i):
            s['timers'].clear()
            depths.move(s,dict(zone='cradle',direction=i,revision=depths.view(s)['revision']))
            d=s['village']['maps']['cradle']
            if 'pending' in d:depths.decide(s,dict(zone='cradle',revision=d['revision'],accept=False))
        step(1)
        for level in range(3):
            road,items,marks=depths.authored_layout('cradle',level)
            avoid={p for p,k in items.items() if k=='rock'}|{p for p,k in marks.items() if k=='rapid'}
            d=s['village']['maps']['cradle']
            self.assertEqual(d['geometry'],2)
            for point in [*(p for p,k in marks.items() if k!='rapid'),(15,15)]:
                for i in trace(road,tuple(d['pos']),point,avoid):step(i)
            s=server.migrate(json.loads(json.dumps(s)))
            before=depths.view(s)
            self.assertEqual(before['goal']['done'],before['goal']['total'])
            self.assertIsNotNone(before['guardian'])
            for _ in range(16):
                view=depths.view(s)
                if view['level']!=level:break
                g=view['guardian']
                op='dodge' if g['move']=='current' else 'guard' if g['warning'] or s['energy']<4 else 'strike'
                depths.fight_guardian(s,dict(op=op,zone='cradle',revision=view['revision']))
            self.assertEqual(depths.view(s)['level'],level+1)
        self.assertEqual(s['essence'],6)
