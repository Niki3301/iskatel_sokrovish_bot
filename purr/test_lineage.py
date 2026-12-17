import copy, unittest
import server, cycles, lineage

class Growth(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.b=self.s['bell']

    def do(self,key,op='talent'):
        server.act(self.s,dict(kind='bell',op=op,id=key,rev=self.b['rev']))

    def test_old_save_no_changes(self):
        self.b.pop('tree')
        self.s.update(xp=1020,coins=177,skills=['claw'])
        before=copy.deepcopy(self.s)
        server.migrate(self.s)
        self.assertEqual(lineage.budget(self.s),30)
        self.assertEqual(lineage.active(self.s),-1)
        self.b.pop('tree')
        self.assertEqual(self.s,before)

    def test_all_nodes(self):
        self.s.update(xp=300,skills=[p[2] for p in lineage.PATHS])
        seen=set()
        for i in range(10):
            for j in range(10):
                self.do(10*i+j)
            seen.update(self.b['tree']['nodes'])
            self.assertEqual(lineage.active(self.s),i)
            self.do(None,'reset_tree')
        self.assertEqual(seen,set(range(100)))

    def test_hybrids(self):
        self.s.update(xp=150,skills=[p[2] for p in lineage.PATHS])
        for i,(l,r,_) in enumerate(lineage.PAIRS):
            for k in (l,r):
                for j in range(3):self.do(10*k+j)
            self.assertEqual(lineage.active(self.s),10+i)
            snapshot=server.public_player('tmp',self.s)
            self.assertEqual(snapshot['form'],10+i)
            self.assertNotIn('tree',snapshot)
            t=cycles.traits(self.s)
            self.do(-1,'skin')
            self.assertEqual(lineage.active(self.s),-1)
            self.assertEqual(cycles.traits(self.s),t)
            self.do(None,'reset_tree')
            self.assertEqual(lineage.forms(self.s),[])

    def test_guards(self):
        for key in (False,-1,100,1.0,{},0):
            with self.assertRaises(ValueError):self.do(key)
        with self.assertRaises(ValueError):self.do(11,'skin')
        self.s.update(power=3)
        with self.assertRaises(ValueError):self.do(9)
        self.do(0)
        with self.assertRaises(ValueError):self.do(1)
        self.s['xp']=300
        with self.assertRaises(ValueError):self.do(0)
        with self.assertRaises(ValueError):server.act(self.s,dict(kind='bell',op='talent',rev=0,id=1))
        self.assertEqual(self.b['tree']['nodes'],[0])
        self.b['battle']={'turn':0}
        with self.assertRaises(ValueError):self.do(None,'reset_tree')

    def test_conditional_hit(self):
        self.s.update(power=3,wild_hit={})
        self.do(0)
        for hp,dmg in [(10,11),(9,10)]:
            self.assertEqual(lineage.combat(self.s,dict(hp=hp,max=10),'wild_strike',10,1),dmg)

    def test_collect_once(self):
        base=cycles.traits(self.s)
        self.b['stats'].update(force=30,find=10)
        t=cycles.traits(self.s)
        self.assertGreater(t['rate'],base['rate'])
        self.b['seen']-=99999
        cycles.accrue(self.s)
        dust=self.b['dust']
        self.do(None,'claim')
        self.assertEqual(self.b['dust'],dust+8*t['rate'])
        with self.assertRaises(ValueError):self.do(None,'claim')
