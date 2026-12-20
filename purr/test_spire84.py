import json
import unittest

import canals83
import dam82
import raincity
import server
import spire84 as sp
import terrain


class SpireStory(unittest.TestCase):
    def make(self,point=sp.GUIDE):
        return server.migrate(dict(server.fresh(),x=point[0],y=point[1]))

    def run_action(self,s,kind,**args):
        return server.act(s,dict(kind=kind,**args))

    def stand(self,s,p):
        s.update(x=p[0],y=p[1],sx=0,sy=0)

    def test_map_continues_from_canals_at_both_water_levels(self):
        for low in (False,True):
            source=dam82.FAR_BANK
            visited={source};queue=[source]
            for x,y in queue:
                for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if p in visited or not (41<=p[0]<=51 and -5<=p[1]<=22):
                        continue
                    if not terrain.blocked('cradle',*p,water_low=low):
                        visited.add(p);queue.append(p)
            self.assertTrue({sp.ENTRY,sp.GUIDE,sp.SUMMIT,sp.NORTH,sp.WEST,canals83.NORTH}<=visited)
            self.assertEqual(raincity.quarter(self.make(sp.ENTRY)),'spire')

    def test_all_new_districts_can_be_walked_from_fresh_cradle(self):
        s=self.make((0,0))
        for end in (raincity.WEST,(19,18),(28,20),dam82.RELAY,canals83.ENTRY,sp.SUMMIT):
            start=s['x'],s['y'];prev={start:None};queue=[start]
            for x,y in queue:
                if (x,y)==end:break
                for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if p in prev or max(map(abs,p))>52 or terrain.blocked('cradle',*p):
                        continue
                    prev[p]=(x,y)
                    queue.append(p)
            steps=[];pos=end
            while prev[pos] is not None:
                steps.append(pos);pos=prev[pos]
            for x,y in reversed(steps):
                self.run_action(s,'move',dx=x-s['x'],dy=y-s['y'])
            self.assertEqual((s['region'],s['x'],s['y']),('cradle',*end))
        self.assertTrue({'market','forge','depot','dam','canals','spire'}<=set(s['rain76']['quarters']))
        self.assertEqual(s['quest'],'new')

    def test_each_faction_has_own_tasks_ending_and_memory(self):
        for faction in sp.CHOICES:
            with self.subTest(faction=faction):
                s=self.make()
                a=lambda k,**kw:self.run_action(s,k,**kw)
                with self.assertRaises(ValueError):a('spire84_light')
                with self.assertRaises(ValueError):a('spire84_choose',faction=[])
                a('spire84_choose',faction=faction)
                with self.assertRaises(ValueError):a('spire84_choose',faction=faction)
                self.stand(s,sp.SUMMIT)
                with self.assertRaises(ValueError):a('spire84_light')
                for i,key in enumerate(sp.STEPS[faction]):
                    self.assertEqual(sp.available(s),key)
                    p=sp.OBJECTIVES[key][0]
                    self.stand(s,p)
                    if key=='lurker':
                        a('rain_engage',foe=sp.WATCH_FOE)
                        m=s['rain76']['run']
                        self.assertEqual(raincity.hazard(m)['tiles'],[0,2])
                        while not m['result']:
                            f=raincity.hazard(m)
                            move='guard' if m['lane'] in f['tiles'] else 'counter' if m['charge'] else 'strike'
                            a('rain_turn',run=m['id'],rev=m['rev'],move=move)
                        self.assertEqual(m['result'],'won')
                        a('rain_leave',run=m['id'],rev=m['rev'])
                    else:
                        with self.assertRaises(ValueError):a('spire84_task',step='invalid')
                        if i==0:
                            with self.assertRaises(ValueError):a('spire84_task',step=sp.STEPS[faction][1])
                        a('spire84_task',step=key)
                        with self.assertRaises(ValueError):a('spire84_task',step=key)
                self.assertIsNone(sp.available(s))
                starting=(s['coins'],s['xp'])
                self.stand(s,sp.SUMMIT)
                a('spire84_light')
                with self.assertRaises(ValueError):a('spire84_light')
                s=server.migrate(json.loads(json.dumps(s)))
                self.assertEqual((s['coins'],s['xp']),(starting[0]+18,starting[1]+26))
                self.assertEqual(s['quest'],'new')
                self.assertIsNone(s['faction'])  # No unrelated faction changed.
                self.assertEqual(sp.view(s)['ending'],sp.ENDINGS[faction])
                self.assertEqual(sp.view(s)['color'],sp.CHOICES[faction][2])
                self.assertEqual(raincity.view(s)['spire_memory'],sp.REACTIONS[faction])
                self.assertFalse(sp.view(self.make())['lit'])

    def test_keeper_remembers_actual_old_events(self):
        s=self.make()
        self.assertIn('Реши, кому',sp.view(s)['history'])
        s['depot81']['cargo']='delivered'
        self.assertIn('ящике',sp.view(s)['history'])
        s['dam82']['stage']='done'
        self.assertIn('вернул плотине ход',sp.view(s)['history'])
