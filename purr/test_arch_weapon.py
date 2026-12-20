import copy
import json
import unittest
import arch_weapon as w
import server
import terrain

class ArchWeapon(unittest.TestCase):
    def fresh(self,x=11,y=14):
        return server.migrate(dict(server.fresh(),x=x,y=y))

    def apply(self,s,kind,**payload):
        attempt=s.get('arch_weapon_run')
        a=dict(kind='arch_weapon_'+kind)
        if attempt:
            r=attempt['battle'];a.update(run=r['id'],rev=r['rev'])
        a.update(payload);w.action(s,a)

    def test_three_distinct_practice_states_no_world_rank_or_economy(self):
        s=self.fresh()
        s.update(power=120,weapon='Обсидиановый коготь',weapon_upgrade=5,coins=40,xp=370)
        keep=copy.deepcopy(s)
        self.assertFalse(terrain.blocked('cradle',*w.POINT))
        self.assertEqual(s['quest'],'new')
        for k,rules in w.DRILLS.items():
            self.apply(s,'start',kit=k)
            r=w.view(s)['run']
            self.assertEqual((r['hp'],r['enemy_hp']),(36,30))
            for move in rules['steps']:
                self.apply(s,'turn',action=move)
                r=w.view(s)['run']
                if move=='flurry':
                    self.assertEqual((r['fx']['damage'],r['prepared']),(11,'recover'))
                    self.assertFalse(next(m for m in r['moves'] if m['key']=='strike')['allowed'])
                elif move=='hook':
                    self.assertEqual((r['player'],r['rival'],r['fx']['damage']),(1,2,0))
                elif move=='windup':
                    self.assertEqual((r['prepared'],r['fx']['damage']),('hammer',0))
                elif move=='slam':
                    self.assertEqual((r['fx']['damage'],r['fx']['harm']),(15,0))
            self.assertEqual(r['status'],'passed')
            s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(w.view(s)['completed'],list(w.DRILLS))
        self.apply(s,'leave')
        self.assertIsNone(w.view(s)['run'])
        self.assertEqual({k:v for k,v in s.items() if not k.startswith('arch_weapon_')},keep)

    def test_gate_and_invalid_revisions_leave_save_unchanged(self):
        f=self.fresh(0,0)
        with self.assertRaisesRegex(ValueError,'Подойди'):self.apply(f,'start',kit='claws')
        s=self.fresh()
        s['rain76']['run']={'active':True}
        with self.assertRaisesRegex(ValueError,'вне боя'):self.apply(s,'start',kit='claws')
        s['rain76']['run']=None
        with self.assertRaises(ValueError):self.apply(s,'start',kit=[])
        self.apply(s,'start',kit='hammer')
        before=copy.deepcopy(s)
        attempts=[dict(run='different',action='windup'),dict(rev=False,action='windup'),dict(action='hook')]
        for a in attempts:
            with self.assertRaises(ValueError):self.apply(s,'turn',**a)
            self.assertEqual(s,before)
        self.apply(s,'turn',action='windup')
        with self.assertRaisesRegex(ValueError,'Ход уже изменился'):self.apply(s,'turn',action='slam',rev=0)
        s['x']=7
        with self.assertRaisesRegex(ValueError,'Подойди'):self.apply(s,'turn',action='slam')
        self.apply(s,'leave')
        self.assertNotIn('arch_weapon_run',s)

    def test_any_wrong_legal_move_is_retryable_and_no_completion(self):
        samples={'claws':('brace',),'chain':('left',),'hammer':('windup','left')}
        for k,moves in samples.items():
            s=self.fresh()
            self.apply(s,'start',kit=k)
            old=w.view(s)['run']['id']
            for move in moves:self.apply(s,'turn',action=move)
            self.assertEqual(w.view(s)['run']['status'],'retry')
            self.assertEqual(w.view(s)['completed'],[])
            with self.assertRaisesRegex(ValueError,'Начни или повтори'):self.apply(s,'turn',action='strike')
            self.apply(s,'start',kit=k)
            self.assertNotEqual(w.view(s)['run']['id'],old)
            for move in w.DRILLS[k]['steps']:self.apply(s,'turn',action=move)
            self.assertEqual(w.view(s)['completed'],[k])
