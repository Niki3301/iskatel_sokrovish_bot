import copy
import unittest

import dojo
import server


SOLUTIONS={
 'predator':'pounce rake backstep pounce rake',
 'guard':'brace strike strike parry strike riposte bash',
 'echo':'brace strike strike decoy ambush slip decoy ambush',
}


class DojoTests(unittest.TestCase):
    def test_all_nine_moves_appear_in_successful_bouts(self):
        for style,route in SOLUTIONS.items():
            r=dojo.start(style)
            moves=route.split()
            self.assertTrue({m[0] for m in dojo.SPECIAL[style]}.issubset(moves))
            for move in moves:
                self.assertTrue(dojo.allowed(r,move), (style,move,r))
                dojo.turn(r,move)
                self.assertNotEqual(r['player'],r['rival'])
                self.assertTrue(dojo.inside(r['player']) and dojo.inside(r['rival']))
            self.assertEqual(r['result'],'win')
            with self.assertRaises(ValueError):
                dojo.turn(r,'brace')

    def test_forecast_roles_and_state_isolation(self):
        s=server.migrate(server.fresh())
        world=copy.deepcopy(s)
        dojo.apply(s,dict(kind='dojo_start',style='guard'))
        r=s['dojo_run']
        self.assertEqual(dojo.forecast(r)['tiles'],[r['player']])
        with self.assertRaises(ValueError):
            dojo.apply(s,dict(kind='dojo_start',style='echo'))
        spoof=dict(kind='dojo_turn',run=r['id'],rev=0,action='ambush')
        with self.assertRaises(ValueError):
            dojo.apply(s,spoof)
        valid=dict(spoof,action='parry')
        dojo.apply(s,valid)
        self.assertTrue(r['charge'])
        self.assertEqual(r['hp'],dojo.PLAYER_HP)
        self.assertFalse(dojo.allowed(r,'parry'))
        with self.assertRaises(ValueError):
            dojo.apply(s,valid)
        with self.assertRaises(ValueError):
            dojo.apply(s,dict(valid,rev=True,action='brace'))
        dojo.apply(s,dict(kind='dojo_exit',run=r['id'],rev=1))
        self.assertEqual(s,world)

    def test_loss_and_visible_decoy_counter(self):
        r=dojo.start('echo')
        dojo.turn(r,'decoy')
        self.assertEqual(r['hp'],dojo.PLAYER_HP)
        self.assertTrue(r['charge'])
        self.assertEqual(r['fx']['from_cell'],1)
        self.assertIn('двойника',r['history'][-1])
        duel=dojo.start('guard')
        for _ in range(dojo.LIMIT):
            if duel['result']:break
            dojo.turn(duel,'brace')
        self.assertEqual(duel['result'],'loss')
