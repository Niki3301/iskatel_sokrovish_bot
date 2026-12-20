import copy
import unittest

import arena_rank
import rain_gear as gear
import raincity
import server


class RainGearTest(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s.update(x=24,y=22,coins=50)

    def scout(self,k):
        for x,y,*_ in gear.TRAILS[k][1]:
            self.s.update(x=x,y=y)
            server.act(self.s,{'kind':'gear78_scout','key':k})

    def test_routes_locked_by_order_and_location(self):
        with self.assertRaises(ValueError):gear.act(self.s,{'kind':'gear78_scout','key':'roof'})
        self.scout('roof')
        self.assertTrue(gear.source(self.s,'roof'))
        self.assertFalse(gear.source(self.s,'market'))
        with self.assertRaises(ValueError):gear.act(self.s,{'kind':'gear78_scout','key':'roof'})
        self.scout('market')
        self.assertTrue(gear.source(self.s,'market'))

    def test_journal_craft_equip_and_atomic_rejections(self):
        data={'kind':'gear78_craft','key':'shell'}
        with self.assertRaises(ValueError):server.act(self.s,data)
        self.s['rain_exp77_awards']=['solo']
        self.s['coins']=7
        with self.assertRaises(ValueError):server.act(self.s,data)
        self.s['coins']=50
        self.s['rain76']['won']=['smelter']
        for k in ('shell','hammer'):
            server.act(self.s,dict(data,key=k))
            self.assertIsNone(gear.active(self.s))
            server.act(self.s,{'kind':'gear78_equip','key':k})
        self.assertEqual(self.s['coins'],34)
        self.assertEqual(gear.active(self.s),'forge')
        self.assertEqual(gear.view(self.s)['active'],'forge')
        self.assertIsNone(gear.active(server.migrate(server.fresh())))
        before=copy.deepcopy(self.s['loot'])
        with self.assertRaises(ValueError):server.act(self.s,data)
        self.assertEqual(before,self.s['loot'])
        self.assertEqual(self.s['coins'],34)
        self.assertEqual({i['bonus'] for i in self.s['loot']},{0})

    def test_each_trigger_and_no_default_bonus(self):
        m=raincity.start('scout');m['beat']=1
        raincity.turn(m,'strike')
        self.assertEqual(m['hp'],10)
        m=raincity.start('scout');m.update(beat=1,gear78='copper')
        raincity.turn(m,'strike')
        self.assertEqual(m['hp'],6)
        m=raincity.start('scout');m['gear78']='river'
        raincity.turn(m,'left');self.assertTrue(m['river_ready'])
        raincity.turn(m,'strike')
        self.assertEqual(m['hp'],5)
        self.assertNotIn('river_ready',m)
        m=raincity.start('scout');m['gear78']='forge'
        raincity.turn(m,'guard')
        self.assertEqual(m['hero'],45)
        raincity.turn(m,'counter')
        self.assertEqual(m['hp'],3)
        self.assertFalse(m['charge'])

    def test_replay_does_not_duplicate_reward(self):
        self.s.update(x=15,y=12)
        self.s['rain76']['won']=['scout']
        with self.assertRaises(ValueError):server.act(self.s,{'kind':'rain_engage','foe':'scout'})
        server.act(self.s,{'kind':'rain_engage','foe':'scout','practice':True})
        m=self.s['rain76']['run']
        m['hp']=1;m['beat']=1
        server.act(self.s,{'kind':'rain_turn','run':m['id'],'rev':0,'move':'strike'})
        self.assertEqual(m['result'],'won')
        self.assertEqual(self.s['rain76']['won'],['scout'])
        self.assertEqual(self.s['coins'],50)

    def test_arena_has_no_gear_or_status_modifiers(self):
        self.assertEqual(arena_rank.mark({'wins':3,'games':4}),'')
        self.assertEqual(arena_rank.mark({'wins':0,'games':5}),'◈ Печать арены')
        self.assertEqual(arena_rank.mark({'wins':5,'games':10}),'◇ Коготь арены')
        self.assertEqual(arena_rank.mark({'wins':15,'games':20}),'◆ Грань грозы')
