import unittest
import server,realm

class Dream(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.s['public_id']='kit'
    def start(self):
        server.act(self.s,dict(kind='moon_start'))
        return self.s['moon']
    def turn(self,move):
        m=self.s['moon']
        a=dict(kind='moon_turn',move=move,step=m['step'],id=m['id'])
        server.act(self.s,a)
        return a
    def clear(self,oath,seed):
        m=self.start();m['pattern']=seed
        for _ in range(50):
            if m['phase']=='gift':self.turn(['thorn','spring'][m['wave']])
            elif m['phase']=='fight':
                heavy=(m['turn']+seed+m['wave'])%3==2
                self.turn('burst' if m['focus']==3 else 'parry' if heavy else 'cut')
            else:break
        self.assertEqual(m['phase'],'oath')
        last=self.turn(oath)
        with self.assertRaises(ValueError):server.act(self.s,last)
        self.turn('exit')
    def test_regions(self):
        for z in realm.ZONES:
            self.s['region']=z
            before=self.s['xp']
            for seed in range(3):self.clear('free' if seed==0 else 'keep',seed)
            self.assertEqual(self.s['xp'],before+24)
            self.assertEqual(self.s['moons'][z],'free')
        self.assertEqual(len(self.s['moons']),12)
    def test_ember(self):
        self.clear('keep',1)
        self.assertEqual(realm.extra_damage(self.s,'wolf'),2)
        self.assertEqual(self.s['essence'],2)
    def test_rules(self):
        self.s['x']=4
        with self.assertRaises(ValueError):self.start()
        self.s['x']=0
        m=self.start()
        for move in ['burst','keep','spring']:
            with self.assertRaises(ValueError):self.turn(move)
        with self.assertRaises(ValueError):server.act(self.s,dict(kind='move',dx=1,dy=0))
        a=self.turn('cut')
        with self.assertRaises(ValueError):server.act(self.s,a)
        self.turn('exit');self.start()
        a['step']=0
        with self.assertRaises(ValueError):server.act(self.s,a)
