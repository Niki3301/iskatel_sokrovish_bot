import json,unittest
import depths,hearth,server

class FloorStyles(unittest.TestCase):
    def start(self,level,variant=2):
        s=server.migrate(server.fresh());s.update(first_night='flee')
        s['x'],s['y']=hearth.site('cradle');v=s['village'];v['choices']['cradle']=0
        g=dict(turn=1,hp=22+8*level,retreat=[14,15])
        if variant:g['variant']=variant
        v['maps']={'cradle':dict(level=level,pos=[15,15],revision=0,used=[],guardian=g)}
        return s

    def hit(self,s,op):
        server.act(s,dict(kind='depth_guardian',zone='cradle',op=op,revision=depths.view(s)['revision']))

    def test_river_dodge_better_than_bracing_and_not_universal(self):
        s=self.start(1)
        self.assertEqual(depths.view(s)['guardian']['move'],'current')
        other=server.migrate(json.loads(json.dumps(s)))
        self.hit(s,'dodge');self.hit(other,'guard')
        self.assertEqual((depths.view(s)['guardian']['hp'],depths.view(other)['guardian']['hp']),(22,27))
        self.assertRaises(ValueError,self.hit,s,'dodge')

    def test_mirror_rewards_waiting_for_telegraph(self):
        s=self.start(2);self.assertEqual(depths.view(s)['guardian']['move'],'mirror')
        other=server.migrate(json.loads(json.dumps(s)))
        self.hit(s,'guard');self.hit(other,'strike')
        self.assertEqual((s['hp'],other['hp']),(100,83))
        self.assertEqual((depths.view(s)['guardian']['hp'],depths.view(other)['guardian']['hp']),(30,35))

    def test_saved_guardian_keeps_original_pattern(self):
        s=self.start(1,0)
        self.assertEqual(depths.view(s)['guardian']['move'],'strike')
        self.assertRaises(ValueError,self.hit,s,'dodge')


    def at_neighbor(self,s,level,p):
        d=s['village']['maps']['cradle']
        road,_=depths.layout('cradle',level)
        i,pos=next((i,[p[0]-dx,p[1]-dy]) for i,(dx,dy) in enumerate(depths.DIRECTIONS)
                   if (p[0]-dx,p[1]-dy) in road)
        d['pos']=pos
        return i

    def step(self,s,level,p):
        i=self.at_neighbor(s,level,p);s['timers'].clear()
        server.act(s,dict(kind='depth',zone='cradle',direction=i,revision=depths.view(s)['revision']))

    def test_mine_objective_gates_stairs_and_reward_cannot_repeat(self):
        s=self.start(0)
        d=s['village']['maps']['cradle'];d['route']=1;del d['guardian']
        self.step(s,0,(15,15));self.assertIsNone(depths.view(s)['guardian'])
        point=next(iter(depths.landmarks('cradle',0)))
        supply=s['village']['supplies']
        self.step(s,0,point)
        self.step(s,0,point)
        s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(depths.view(s)['goal']['done'],1)
        self.assertEqual(s['village']['supplies'],supply+2)
        self.step(s,0,(15,15));self.assertIsNotNone(depths.view(s)['guardian'])

    def test_river_shuts_off_rapids_and_hall_needs_two_names(self):
        s=self.start(1);d=s['village']['maps']['cradle'];d['route']=1;del d['guardian']
        marks=depths.landmarks('cradle',1)
        rapid=next(p for p,k in marks.items() if k=='rapid')
        sluice=next(p for p,k in marks.items() if k=='sluice')
        s['energy']=100;self.step(s,1,rapid);self.assertEqual(s['energy'],97)
        self.step(s,1,sluice)
        s['energy']=100;self.step(s,1,rapid);self.assertEqual(s['energy'],100)
        d.update(level=2,used=[])
        a,b=depths.landmarks('cradle',2)
        self.step(s,2,a);self.step(s,2,(15,15));self.assertIsNone(depths.view(s)['guardian'])
        self.step(s,2,b);self.step(s,2,(15,15));self.assertIsNotNone(depths.view(s)['guardian'])
