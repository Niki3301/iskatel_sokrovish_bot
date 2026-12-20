import json
import unittest
import district94 as d
import raincity
import server

class District94(unittest.TestCase):
    def fresh(self):
        return server.migrate(dict(server.fresh(),x=18,y=18))

    def go(self,s,point):
        s['x'],s['y']=d.SITES[point][:2]
        self.assertFalse(raincity.collision('cradle',s['x'],s['y']))

    def choose(self,s,route):
        return raincity.action(s,dict(kind='lantern94_choose',route=route,rev=d.state(s)['rev']))

    def step(self,s,choice,rev=None):
        return raincity.action(s,dict(kind='lantern94_act',choice=choice,rev=d.state(s)['rev'] if rev is None else rev))

    def test_all_paths_are_distinct_and_reward_exactly_once(self):
        other=self.fresh()
        outcomes=[]
        for route in d.ROUTES:
            s=self.fresh()
            self.choose(s,route)
            for point,_,_,correct in d.STEPS[route]:
                self.go(s,point)
                self.step(s,correct)
                s=server.migrate(json.loads(json.dumps(s)))
            self.assertEqual((s['coins'],s['xp']),(12,18))
            v=raincity.view(s)['lantern94']
            outcomes.append(v['ending'][0])
            self.assertEqual(v['outcome'],route)
            self.assertIsNone(v['task'])
            with self.assertRaises(ValueError):self.step(s,0)
            self.assertEqual((s['coins'],s['xp']),(12,18))
        self.assertEqual(len(set(outcomes)),3)
        self.assertIsNone(d.state(other)['outcome'])

    def test_distant_action_stale_request_boolean_and_invalid_route(self):
        s=self.fresh()
        for bad in ([],False,None,'bad'):
            with self.assertRaises(ValueError):self.choose(s,bad)
        self.choose(s,'roof')
        with self.assertRaises(ValueError):self.step(s,0)
        self.go(s,'lantern_roof')
        with self.assertRaises(ValueError):self.step(s,True)
        with self.assertRaises(ValueError):self.step(s,0,0)
        self.assertEqual(d.state(s)['step'],0)
        self.step(s,0)
        with self.assertRaises(ValueError):self.step(s,0,1)
        self.assertEqual(d.state(s)['step'],1)

    def test_wrong_choice_retry_and_change_route_at_caravan(self):
        s=self.fresh()
        self.choose(s,'tunnel')
        self.go(s,'lantern_tunnel')
        self.step(s,0)
        self.assertEqual((d.state(s)['step'],s['coins']),(0,0))
        with self.assertRaises(ValueError):
            raincity.action(s,dict(kind='lantern94_reset',rev=d.state(s)['rev']))
        self.go(s,'lantern_board')
        raincity.action(s,dict(kind='lantern94_reset',rev=d.state(s)['rev']))
        self.choose(s,'street')
        self.assertEqual(d.state(s)['route'],'street')

    def test_legacy_and_other_zone_have_no_active_district(self):
        s=self.fresh()
        self.assertIsNone(raincity.view(s)['lantern94']['outcome'])
        s['region']='forest'
        self.assertIsNone(raincity.view(s)['lantern94'])
        with self.assertRaises(ValueError):self.choose(s,'street')

    def finish(self,s,route):
        self.choose(s,route)
        for point,_,_,correct in d.STEPS[route]:
            self.go(s,point)
            self.step(s,correct)

    def use(self,s,service,rev=None):
        return raincity.action(s,dict(kind='lantern94_use',service=service,rev=d.state(s)['rev'] if rev is None else rev))

    def test_market_requires_ending_proximity_funds_and_is_one_purchase(self):
        s=self.fresh()
        self.go(s,'lantern_cart')
        with self.assertRaises(ValueError):self.use(s,'market')
        self.go(s,'lantern_board');self.finish(s,'street')
        self.go(s,'lantern_board')
        with self.assertRaises(ValueError):self.use(s,'market')
        self.go(s,'lantern_cart')
        with self.assertRaises(ValueError):self.use(s,'ferry')
        s['coins']=4
        with self.assertRaises(ValueError):self.use(s,'market')
        s['coins']=12
        rev=d.state(s)['rev']
        self.use(s,'market')
        self.assertEqual((s['coins'],s['xp'],s['inventory'].count('Лечебная трава')),(7,18,1))
        s=server.migrate(json.loads(json.dumps(s)))
        self.assertTrue(raincity.view(s)['lantern94']['service']['sold'])
        with self.assertRaises(ValueError):self.use(s,'market',rev)
        with self.assertRaises(ValueError):self.use(s,'market')
        self.assertEqual((s['coins'],s['xp'],s['inventory'].count('Лечебная трава')),(7,18,1))

    def test_ferry_two_dry_docks_stale_and_wrong_region_no_rewards(self):
        s=self.fresh()
        self.go(s,d.FERRY[0])
        with self.assertRaises(ValueError):self.use(s,'ferry')
        self.go(s,'lantern_board');self.finish(s,'tunnel')
        self.go(s,'lantern_board')
        with self.assertRaises(ValueError):self.use(s,'ferry')
        for dock in d.FERRY:
            self.assertEqual(raincity.GRID[d.SITES[dock][:2]],'p')
        self.go(s,d.FERRY[0])
        s.update(sx=290,sy=250,pace=990)
        r=d.state(s)['rev']
        self.use(s,'ferry')
        self.assertEqual((s['x'],s['y']),d.SITES[d.FERRY[1]][:2])
        self.assertEqual((s['sx'],s['sy'],s['pace']),(0,0,0))
        self.assertIn('forge',s['rain76']['quarters'])
        with self.assertRaises(ValueError):self.use(s,'ferry',r)
        s=server.migrate(json.loads(json.dumps(s)))
        self.use(s,'ferry')
        self.assertEqual((s['x'],s['y']),d.SITES[d.FERRY[0]][:2])
        self.assertEqual((s['coins'],s['xp'],s['inventory']),(12,18,[]))
        s['region']='forest'
        with self.assertRaises(ValueError):self.use(s,'ferry')
