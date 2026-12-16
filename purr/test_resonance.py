import unittest,json
import realm,server,wild,hunt,resonance

class Resonance(unittest.TestCase):
    def begin(self,element='fire',zone='cradle'):
        s=server.migrate(dict(server.fresh(),x=-5,y=-2,element=element,region=zone))
        server.act(s,dict(kind='hunt_start',serial=0,mode='rift'))
        return s

    def test_elements_and_replay(self):
        for element in resonance.ELEMENTS:
            s=self.begin(element)
            a,b=s['pack']
            a.update(x=-4,y=-2,hp=100,max=100)
            b.update(x=-5,y=-3,hp=100,max=100)
            server.act(s,dict(kind='wild_sweep',turn=0,foe=a['id']))
            s=server.migrate(json.loads(json.dumps(s)))
            self.assertEqual(s['hunts']['run']['crystal']['hits'],2)
            cmd=dict(kind='wild_strike',turn=1,foe=a['id'],element='fake',damage=9999)
            s['timers'].clear()
            server.act(s,cmd)
            self.assertEqual(s['wild_hit']['burst']['element'],element)
            self.assertIsNone(s['hunts']['run']['crystal'])
            self.assertEqual(s['pack'][1]['hp'],92-{'fire':14,'storm':8,'ice':5}[element])
            self.assertEqual(s['energy'],90 if element=='storm' else 82)
            self.assertEqual(s['pack'][1]['mode']=='stun',element=='ice')
            with self.assertRaises(ValueError):server.act(s,cmd)
            s['timers'].clear()
            server.act(s,dict(cmd,turn=2))
            self.assertNotIn('burst',s['wild_hit'])

    def test_all_wardens(self):
        pairs=set()
        for zone in realm.ZONES:
            s=self.begin(zone=zone)
            r=s['hunts']['run'];r['wave']=20
            hunt.wave(s,r,wild.pursuit(zone,(s['x'],s['y'])))
            self.assertEqual(len(s['pack']),8)
            m=s['pack'][0];pairs.add((m['curse'],m['weak']))
            m['hp']-=6
            dmg=resonance.incoming(s,m,7)
            expected=[(93,6,7),(100,2,7),(100,6,10),(100,6,21)][realm.ZONES.index(zone)//3]
            self.assertEqual((s['energy'],m['max']-m['hp'],dmg),expected)
        self.assertEqual(len(pairs),12)
