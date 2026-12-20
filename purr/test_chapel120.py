"""Private chapel choice over the unchanged main City routes."""
import unittest
from copy import deepcopy
from collections import deque
import chapel120 as chapel
import raincity
import server
import terrain

class Chapel120(unittest.TestCase):
    def profile(self,x=9,y=12):
        return server.migrate(dict(server.fresh(),x=x,y=y))

    def length(self,start,end,lit):
        q=deque([(start,0)])
        seen={start}
        while q:
            (x,y),n=q.popleft()
            if (x,y)==end:return n
            for point in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if point in seen or max(map(abs,point))>25 or terrain.blocked('cradle',*point,chapel_lit=lit):
                    continue
                q.append((point,n+1));seen.add(point)

    def test_existing_paths_and_two_tile_shortcut(self):
        for lit in (False,True):
            self.assertIsNotNone(self.length(chapel.CLUE,raincity.WEST,lit))
            self.assertIsNotNone(self.length(chapel.CLUE,raincity.NORTH,lit))
        roof=raincity.SITES['roof'][:2]
        self.assertEqual(self.length(chapel.CLUE,roof,False),9)
        self.assertEqual(self.length(chapel.CLUE,roof,True),7)
        self.assertTrue(terrain.blocked('forest',*chapel.SIDE_GATE,chapel_lit=True)==terrain.blocked('forest',*chapel.SIDE_GATE))

    def test_pre120_profile_and_choice_retries(self):
        s=self.profile()
        del s['rain76']['chapel']
        self.assertEqual(server.migrate(s)['rain76']['chapel'],'')
        snapshot={k:deepcopy(s[k]) for k in ('inventory','xp','coins','quest')}
        for _ in range(3):server.act(s,dict(kind='chapel_ward',value='lit'))
        self.assertEqual(s['events'].count(chapel.EVENTS['lit']),1)
        self.assertEqual(snapshot,{k:s[k] for k in snapshot})
        with self.assertRaises(ValueError):server.act(s,dict(kind='chapel_ward',value='sealed'))
        self.assertEqual(chapel.view(s)['state'],'lit')

    def test_remote_and_non_world_actors_cannot_activate(self):
        for edits in [dict(x=0,y=0),dict(hp=0),dict(region='forest'),dict(echo={'active':True})]:
            s=self.profile();s.update(edits)
            with self.assertRaises(ValueError):chapel.choose(s,dict(value='lit'))
            self.assertFalse(s['rain76']['chapel'])
        s=self.profile()
        with self.assertRaises(ValueError):chapel.choose(s,dict(value=['lit']))
        s['embers']['lane']=0
        with self.assertRaises(ValueError):chapel.choose(s,dict(value='lit'))

    def test_gate_moves_and_migration_after_arrival(self):
        gate=chapel.SIDE_GATE
        common=(gate[0]-1,gate[1])
        sealed=self.profile()
        server.act(sealed,dict(kind='chapel_ward',value='sealed'))
        sealed.update(x=common[0],y=common[1])
        with self.assertRaises(ValueError):server.act(sealed,dict(kind='move',dx=1,dy=0))
        server.act(sealed,dict(kind='move',dx=1000,dy=0,analog=True))
        self.assertEqual((sealed['x'],sealed['y']),common)
        self.assertNotIn('Боковой проход часовни',sealed['rain76']['entries'])
        for analog in (False,True):
            lit=self.profile()
            server.act(lit,dict(kind='chapel_ward',value='lit'))
            lit.update(x=common[0],y=common[1])
            server.act(lit,dict(kind='move',dx=1000 if analog else 1,dy=0,analog=analog))
            self.assertEqual((lit['x'],lit['y']),gate)
            self.assertIn('Боковой проход часовни',lit['rain76']['entries'])
            # Loading while standing in the altered wall must not relocate this hero.
            self.assertEqual((server.migrate(lit)['x'],lit['y']),gate)

if __name__=='__main__':unittest.main()
