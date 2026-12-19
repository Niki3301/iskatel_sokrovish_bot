import json
import unittest
import hearth, server, terrain, witness


class WitnessChapter(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s['first_night']='flee'

    def act(self,op,rev=None,**extra):
        if rev is None:rev=self.s['witness_log']['rev']
        server.act(self.s,dict(kind='witness',op=op,rev=rev,**extra))

    def test_locked_and_alternative_to_dying(self):
        self.assertFalse(witness.view(self.s)['open'])
        with self.assertRaises(ValueError):self.act('meet')
        x,y=hearth.site('cradle');self.s.update(x=x,y=y)
        server.act(self.s,dict(kind='village',op='discover',zone='cradle',rev=0,choice=0))
        with self.assertRaises(ValueError):self.act('meet')
        self.s.update(x=0,y=0)
        self.act('meet')
        self.assertIn('не прошёл мимо',witness.view(self.s)['lines'][0])
        self.assertEqual(self.s['witness_log']['falls'],0)

    def test_defeat_unlock_is_persistent_and_not_counted_twice(self):
        self.s.update(x=-3,y=2,hp=1)
        server.act(self.s,dict(kind='attack',target='wolf'))
        self.assertEqual(self.s['hp'],0)
        self.assertEqual(self.s['witness_log']['falls'],1)
        self.assertTrue(witness.view(self.s)['open'])
        self.s=server.migrate(json.loads(json.dumps(self.s)))
        server.act(self.s,dict(kind='return_home'))
        self.act('meet')
        self.assertIn('помню, как недавно огонь погас',witness.view(self.s)['lines'][0])
        self.assertEqual(self.s['witness_log']['falls'],1)

    def test_order_and_immutable_reward(self):
        for choice in ('share','keep'):
            with self.subTest(choice=choice):
                self.setUp()
                self.s['remnants']['cradle']=[0]
                self.act('meet')
                self.assertEqual(len(witness.view(self.s)['lines']),1)
                with self.assertRaises(ValueError):self.act('finish',choice=choice)
                for i,(x,y) in enumerate(witness.POINTS,1):
                    self.assertFalse(terrain.blocked('cradle',x,y))
                    self.s.update(x=x,y=y)
                    with self.assertRaises(ValueError):self.act('trace',rev=True)
                    self.act('trace')
                    with self.assertRaises(ValueError):self.act('trace',rev=i)
                    self.s=server.migrate(json.loads(json.dumps(self.s)))
                self.s.update(x=0,y=0)
                self.s['watch']['raid']={'zone':'cradle','ids':['watch-raider']}
                self.assertTrue(witness.view(self.s)['calm'])
                # A camp raid must not interrupt the conversation; this fixture
                # need not construct a full raid because siege has its own tests.
                self.s['watch']['raid']=None
                before=(self.s['xp'],self.s['essence'],self.s['ties'].get('0',0))
                with self.assertRaises(ValueError):self.act('finish',choice='invalid')
                self.act('finish',choice=choice)
                with self.assertRaises(ValueError):self.act('finish',choice=choice)
                self.s=server.migrate(json.loads(json.dumps(self.s)))
                self.assertEqual(witness.view(self.s)['step'],4)
                self.assertEqual(witness.view(self.s)['lines'][-1],witness.CHOICES[choice])
                self.assertEqual((self.s['xp'],self.s['essence'],self.s['ties'].get('0',0)),
                                 (before[0]+24,before[1]+int(choice=='keep'),before[2]+2*int(choice=='share')))
