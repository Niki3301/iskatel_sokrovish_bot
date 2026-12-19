import json,time,unittest
from unittest.mock import patch
import instinct,server


class FieldInstinct(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s.update(x=-4,y=-2,first_night='flee',skills=['claw'])
        self.foe=self.s['pack'][0]
        self.foe.update(hp=300,max=300,elite=True)
        self.now=time.time()

    def act(self,k):
        m=self.s['pack'][0];self.now+=.42
        with patch('time.time',return_value=self.now):
            server.act(self.s,dict(kind='wild_'+k,turn=m['turn'],foe=m['id'],damage=9999))

    def test_build_charge_activate_and_use_three_turns_across_reload(self):
        self.assertRaises(ValueError,self.act,'instinct')
        for _ in range(4):self.act('strike')
        self.assertEqual(self.s['field_focus'],100)
        turn=self.foe['turn'];self.act('instinct')
        self.assertEqual(self.foe['turn'],turn)
        self.assertEqual(instinct.view(self.s,self.now)['left'],3)
        self.assertRaises(ValueError,self.act,'instinct')
        self.s=server.migrate(json.loads(json.dumps(self.s)))
        for left in (2,1,0):
            self.act('strike')
            self.assertEqual(instinct.view(self.s,self.now)['left'],left)
            self.assertEqual(self.s['field_focus'],0)
        self.assertGreater(self.s['pack'][0]['hp'],0)
        self.act('strike')
        self.assertEqual(self.s['field_focus'],25)

    def test_expires_cannot_mitigate_other_beast_or_activity(self):
        self.s.update(field_focus=100,skills=['lord'])
        self.act('instinct')
        self.assertEqual(instinct.defend(self.s,self.foe,10,self.now),3)
        self.assertEqual(instinct.defend(self.s,self.s['pack'][1],10,self.now),10)
        self.s['watch']['raid']={'ids':[]}
        self.assertEqual(instinct.defend(self.s,self.foe,10,self.now),10)
        self.s['watch']['raid']=None
        self.assertEqual(instinct.defend(self.s,self.foe,10,self.now+14),10)
        self.assertEqual(instinct.view(self.s,self.now+14)['left'],0)

    def test_automatic_actions_do_not_charge(self):
        self.foe['elite']=False
        self.act('auto')
        self.assertEqual(self.s.get('field_focus',0),0)
