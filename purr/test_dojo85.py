import unittest
import arena, dojo


class Specializations(unittest.TestCase):
    def run_for(self, kit, **changes):
        run=dojo.start(dojo.KITS[kit]['base'],kit)
        run.update(changes)
        return run

    def test_six_open_without_changing_old_arena(self):
        for k, data in dojo.KITS.items():
            save={'weapon':'Лунный коготь','quest':'help'}
            dojo.apply(save,{'kind':'dojo_start','style':k})
            self.assertEqual(dojo.view(save)['run']['style'],data['base'])
            self.assertEqual(dojo.view(save)['run']['hp'],dojo.PLAYER_HP)
            self.assertEqual(save['weapon'],'Лунный коготь')
            self.assertEqual(save['quest'],'help')
        self.assertEqual(set(arena.STYLES),{'predator','guard','echo'})
        self.assertFalse(arena.STYLES.keys() & dojo.KITS.keys())

    def test_flurry_needs_opening_and_has_recovery(self):
        r=self.run_for('claws',player=2,rival=3)
        self.assertFalse(dojo.allowed(r,'flurry'))
        r['rev']=2
        dojo.turn(r,'flurry')
        self.assertEqual(r['enemy_hp'],19)
        self.assertEqual({m['key'] for m in dojo.view({'dojo_run':r})['run']['moves'] if m['allowed']},
                         {'left','brace'})
        dojo.turn(r,'left')
        self.assertNotIn('prepared',r)

    def test_vault_wide_swing_and_board_edge(self):
        r=self.run_for('chaser',rev=1)
        dojo.turn(r,'cross')
        self.assertEqual((r['player'],r['fx']['harm']),(5,10))
        self.assertFalse(dojo.allowed(self.run_for('chaser',player=3,rival=6),'cross'))

    def test_hammer_interrupt_and_cancel(self):
        r=self.run_for('hammer')
        for move in ('left','windup','slam'):dojo.turn(r,move)
        self.assertEqual(r['fx']['damage'],15)
        r=self.run_for('hammer',rev=4,player=2,rival=4)
        dojo.turn(r,'windup')
        dojo.turn(r,'slam')
        self.assertEqual((r['fx']['damage'],r['fx']['harm']),(0,10))
        self.assertNotIn('prepared',r)
        r=self.run_for('hammer',rev=4,player=2,rival=4)
        dojo.turn(r,'windup')
        dojo.turn(r,'left')
        self.assertEqual(r['hp'],dojo.PLAYER_HP)
        self.assertFalse(dojo.allowed(r,'slam'))

    def test_sentinel_only_catches_lunge(self):
        r=self.run_for('sentinel')
        dojo.turn(r,'catch')
        self.assertEqual((r['hp'],r['rival']),(dojo.PLAYER_HP,5))
        self.assertFalse(dojo.allowed(r,'catch'))

    def test_chain_range_and_opening(self):
        for d in (1,4):
            self.assertFalse(dojo.allowed(self.run_for('chain',rev=2,player=0,rival=d),'hook'))
        r=self.run_for('chain',rev=1,player=0,rival=2)
        self.assertFalse(dojo.allowed(r,'hook'))
        r['rev']=2
        dojo.turn(r,'hook')
        self.assertEqual((r['rival'],r['enemy_hp']),(1,dojo.RIVAL_HP))

    def test_phantom_can_return_but_sweep_still_hits(self):
        r=self.run_for('phantom')
        dojo.turn(r,'shade')
        self.assertEqual((r['player'],r['shadow'],r['hp']),(0,1,dojo.PLAYER_HP))
        dojo.turn(r,'return_shade')
        self.assertEqual((r['player'],r['fx']['harm']),(1,10))
        self.assertFalse(dojo.allowed(r,'return_shade'))
        r=self.run_for('phantom')
        dojo.turn(r,'shade')
        dojo.turn(r,'brace')
        self.assertNotIn('shadow',r)
