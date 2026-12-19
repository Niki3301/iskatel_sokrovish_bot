"""A second chapter follows the saved decision without changing existing rewards."""
import json,unittest
import server, terrain, witness

class Sequel66(unittest.TestCase):
    def make(self,choice,bonded):
        s=server.migrate(server.fresh())
        s.update(first_night='flee')
        s['witness_log'].update(stage=4,rev=4,opening='Старая запись',choice=choice)
        s['remnants']['cradle']=[0]
        if bonded:s['village']['choices']['cradle']=0
        return s

    def send(self,s,op,rev=None):
        server.act(s,dict(kind='witness',op=op,rev=s['witness_log']['rev'] if rev is None else rev))

    def test_both_routes_preserve_original_choice_and_grant_exactly_once(self):
        points=set()
        for branch in witness.BRANCHES:
            with self.subTest(branch=branch):
                s=self.make(branch,False)
                initial_exp=s['xp']
                self.assertRaises(ValueError,self.send,s,'second_trace')
                self.send(s,'second_meet')
                q=witness.view(s)['sequel']
                self.assertFalse(q['scout']);self.assertNotIn('cache',q)
                self.assertRaises(ValueError,self.send,s,'second_scout')
                self.assertRaises(ValueError,self.send,s,'second_trace')
                self.assertFalse(terrain.blocked('cradle',*q['point']))
                points.add(tuple(q['point']))
                s.update(x=q['point'][0],y=q['point'][1])
                self.send(s,'second_trace')
                self.assertRaises(ValueError,self.send,s,'second_close')
                s.update(x=0,y=0)
                self.send(s,'second_close')
                self.assertRaises(ValueError,self.send,s,'second_close')
                s=server.migrate(json.loads(json.dumps(s)))
                self.assertEqual(witness.view(s)['sequel']['step'],3)
                self.assertEqual(s['witness_log']['choice'],branch)
                self.assertEqual(s['xp']-initial_exp,18)
                self.assertEqual(s['ties']['0'],1)
        self.assertEqual(len(points),2)

    def test_scout_reveals_cache_only_when_home_and_claim_is_persistent(self):
        s=self.make('share',True);self.send(s,'second_meet')
        s['village']['trip']={'zone':'cradle','end':9999999999,'amount':1}
        self.assertRaises(ValueError,self.send,s,'second_scout')
        s['village']['trip']=None
        self.send(s,'second_scout')
        self.assertEqual(s['energy'],97)
        self.assertRaises(ValueError,self.send,s,'second_scout',rev=5)
        self.assertRaises(ValueError,self.send,s,'second_cache')
        p=witness.view(s)['sequel']['cache'];s.update(x=p[0],y=p[1])
        self.assertFalse(terrain.blocked('cradle',*p))
        self.send(s,'second_cache')
        s=server.migrate(json.loads(json.dumps(s)))
        self.assertRaises(ValueError,self.send,s,'second_cache')
        self.assertEqual((s['village']['supplies'],s['village']['bond']),(6,1))
        self.assertNotIn('cache',witness.view(s)['sequel'])
