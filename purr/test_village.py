import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import banners,hearth,fireflies,deeds,hunt,realm,server,storage,terrain

class Village(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())

    def do(self,op,**kwargs):
        s=self.s
        a=dict(kind='village',op=op,zone=s['region'],rev=s['village']['rev'],**kwargs)
        server.act(s,a)
        with self.assertRaises(ValueError):server.act(s,a)

    def test_find_and_return(self):
        s=self.s
        with self.assertRaises(ValueError):self.do('discover',choice=0)
        for z in realm.ZONES:
            x,y=hearth.site(z)
            self.assertFalse(terrain.blocked(z,x,y))
            s.update(region=z,x=x,y=y)
            self.do('discover',choice=0)
            with self.assertRaises(ValueError):self.do('discover',choice=1)
        self.assertEqual(len(hearth.view(s)['memories']),12)
        s.update(x=0,y=0)
        self.do('build',building='house')
        self.do('invite')
        self.do('build',building='farm')
        s['village']['field']-=100000
        pre=s['village']['supplies']
        self.do('harvest')
        self.assertEqual(s['village']['supplies'],pre+64)
        with self.assertRaises(ValueError):self.do('harvest')
        self.do('build',building='nest')
        self.do('send')
        with self.assertRaises(ValueError):self.do('collect')
        self.s=server.migrate(json.loads(json.dumps(s)))
        self.s['village']['trip']['end']-=301
        self.do('collect')
        with self.assertRaises(ValueError):self.do('collect')

    def test_forge(self):
        s=self.s
        s['village']['supplies']=20;s['essence']=2
        s['loot']=[dict(id='mine',slot='armor',bonus=2,name='Лист')]
        self.do('build',building='forge')
        with self.assertRaises(ValueError):self.do('temper',item='other')
        self.do('temper',item='mine')
        self.assertEqual(s['loot'][0]['bonus'],3)
        with self.assertRaises(ValueError):self.do('temper',item='mine')
        self.assertEqual(s['essence'],1)

    def test_orders(self):
        s=self.s
        for z in realm.ZONES:
            s.update(region=z,essence=50)
            s['stock'].update(fish=50);s['stock'][z]=50
            s['village']['supplies']=60;s['bell']['dust']=50
            for _ in range(20):
                current=deeds.orders(s)
                if not current:break
                o=current[0];s.update(x=o['x'],y=o['y'])
                a=dict(kind='order',id=o['id'])
                server.act(s,a)
                with self.assertRaises(ValueError):server.act(s,a)
        self.assertEqual(len(set(s['village']['orders'])),100)
        self.assertEqual(len(hunt.MEDALS)+sum(len(x[2]) for x in deeds.SERIES),154)
        a=dict(kind='deed',key='orders',rank=0)
        server.act(s,a)
        with self.assertRaises(ValueError):server.act(s,a)
        self.assertEqual(len(fireflies.LEVELS),50)
        s['lantern']['points']=fireflies.LEVELS[-1]
        server.act(s,dict(kind='lantern_claim',tier=49))

    def test_guild(self):
        with tempfile.TemporaryDirectory() as tmp,storage.database(Path(tmp)/'b.db') as c:
            c.execute('BEGIN IMMEDIATE')
            s=self.s;other=server.migrate(server.fresh())
            a=dict(kind='banner',op='join',team=1,period=banners.week())
            for p in (s,other):
                server.act(p,a,c)
                with self.assertRaises(ValueError):server.act(p,dict(a,team=0),c)
                banners.contribute(c,p,15)
            board=banners.standings(c,s)
            self.assertEqual(board['teams'][1]['members'],2)
            self.assertEqual(board['teams'][1]['score'],30)
            server.act(s,dict(a,op='claim'),c)
            with self.assertRaises(ValueError):server.act(s,dict(a,op='claim'),c)

    def test_boss_and_reload(self):
        s=self.s;s.update(x=-4,y=-2)
        server.act(s,dict(kind='hunt_start',serial=0,mode='rift'))
        for _ in range(400):
            run=s['hunts']['run']
            if run['won']>=10:break
            if run['options']:
                s=server.migrate(json.loads(json.dumps(s)))
                a=dict(kind='hunt_pick',serial=1,wave=run['wave'],key=run['options'][0])
                with self.assertRaises(ValueError):server.act(s,dict(a,key='free'))
                server.act(s,a)
                with self.assertRaises(ValueError):server.act(s,a)
                continue
            m=next(p for p in s['pack'] if p['hp'])
            m.update(x=-5,y=-2)
            s['timers'].clear()
            server.act(s,dict(kind='wild_assist',turn=m['turn'],foe=m['id']))
        self.assertEqual(s['hunts']['stats']['record'],10)
        self.assertEqual(len(s['loot']),1)
        server.act(s,dict(kind='hunt_stop',serial=1))
        self.assertEqual(s['loot'][0]['set'],'Разлом')
        self.assertEqual(len(s['pack']),8)

    def test_depths(self):
        import depths
        self.assertEqual(len({str(depths.describe(i)) for i in range(50)}),50)
        s=self.s
        for z in realm.ZONES:
            x,y=hearth.site(z)
            s.update(region=z,x=x,y=y,hp=100)
            s['village']['choices'][z]=0
            for level in range(3):
                road,items=depths.layout(z,level)
                def paths(origin):
                    q=[origin];routes={origin:[]}
                    for x,y in q:
                        for i,(dx,dy) in enumerate(depths.DIRECTIONS):
                            dest=x+dx,y+dy
                            if dest in road and dest not in routes:
                                routes[dest]=routes[x,y]+[i];q.append(dest)
                    return routes
                current=(1,1)
                self.assertEqual(road,set(paths(current)))
                goals=[p for p,kind in depths.landmarks(z,level).items() if kind!='rapid']
                for target in [*goals,(15,15)]:
                    for i in paths(current)[target]:
                        a=dict(kind='depth',zone=z,direction=i,revision=depths.view(s)['revision'])
                        s['timers'].clear();s['energy']=100
                        server.act(s,a)
                        with self.assertRaises(ValueError):server.act(s,a)
                        if depths.view(s).get('event'):
                            a=dict(kind='depth_event',zone=z,revision=depths.view(s)['revision'],accept=False)
                            server.act(s,a)
                            with self.assertRaises(ValueError):server.act(s,a)
                    current=target
                self.assertEqual(depths.view(s)['guardian']['name'],depths.GUARDIANS[level])
                for _ in range(14):
                    view=depths.view(s)
                    if view['level']!=level:break
                    a=dict(kind='depth_guardian',zone=z,revision=view['revision'],op='guard' if view['guardian']['warning'] else 'strike')
                    s['timers'].clear()
                    server.act(s,a)
                    with self.assertRaises(ValueError):server.act(s,a)
                self.assertEqual(depths.view(s)['level'],level+1)

    def test_depth_guardian_reloads_and_retreats_without_reward(self):
        import depths
        s=self.s
        x,y=hearth.site('cradle');s.update(x=x,y=y)
        v=s['village'];v['choices']['cradle']=0
        road,_=depths.layout('cradle',0)
        i,previous=next((i,[15-dx,15-dy]) for i,(dx,dy) in enumerate(depths.DIRECTIONS) if (15-dx,15-dy) in road)
        v['maps']={'cradle':dict(level=0,pos=previous,revision=0,used=[])}
        server.act(s,dict(kind='depth',zone='cradle',revision=0,direction=i))
        s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(depths.view(s)['guardian']['hp'],22)
        xp=s['xp'];s['timers'].clear()
        server.act(s,dict(kind='depth_guardian',zone='cradle',revision=1,op='retreat'))
        self.assertEqual(depths.view(s)['pos'],previous)
        self.assertIsNone(depths.view(s)['guardian'])
        self.assertEqual(s['xp'],xp)

    def test_companion_habit_and_cooldown(self):
        s=self.s;v=s['village'];v['choices']['cradle']=0;v['levels']['nest']=1
        with patch('hearth.time.time') as clock:
            for i in range(3):
                clock.return_value=1_800_000_000+i*hearth.CARE_WAIT
                self.do('play')
                with self.assertRaises(ValueError):self.do('pet')
            self.assertEqual((v['bond'],s['energy']),(6,91))
            self.assertEqual(hearth.companion(v)['habit'],'scout')
            self.do('send')
            self.assertEqual(v['trip']['amount'],3)
            clock.return_value+=hearth.CARE_WAIT
            with self.assertRaises(ValueError):self.do('pet')
            self.s=server.migrate(json.loads(json.dumps(s)))
            self.assertEqual(hearth.companion(self.s['village'])['habit'],'scout')

    def test_depth_instinct_is_server_owned_and_expires(self):
        import depths
        s=self.s;x,y=hearth.site('cradle');s.update(x=x,y=y,skills=['lord'],depth_focus=75)
        self.assertEqual(set(depths.INSTINCT),set(realm.SKILLS))
        v=s['village'];v['choices']['cradle']=0
        v['maps']={'cradle':dict(level=2,pos=[15,15],revision=0,used=[],guardian=dict(hp=38,turn=0,retreat=[14,15]))}
        def action(op):
            s['timers'].clear()
            return dict(kind='depth_guardian',op=op,zone='cradle',revision=depths.view(s)['revision'])
        with self.assertRaises(ValueError):server.act(s,dict(action('instinct'),charge=100))
        server.act(s,action('strike'))
        self.assertEqual(depths.view(s)['guardian']['instinct']['charge'],100)
        server.act(s,dict(action('instinct'),skill='claw'))
        self.assertEqual(depths.view(s)['guardian']['instinct']['name'],'Стойка стража')
        s=server.migrate(json.loads(json.dumps(s)))
        self.assertEqual(depths.view(s)['guardian']['instinct']['turns'],3)
        with self.assertRaises(ValueError):server.act(s,action('instinct'))
        server.act(s,action('strike'))
        self.assertEqual(s['hp'],90)
        server.act(s,action('guard'));server.act(s,action('guard'))
        self.assertEqual(depths.view(s)['guardian']['instinct']['turns'],0)
        self.assertEqual(s['depth_focus'],0)

    def test_server_probe(self):
        from smoke import start
        from urllib.request import urlopen,Request
        with tempfile.TemporaryDirectory() as tmp,patch.object(server,'DB',Path(tmp)/'health.db'):
            http=start()
            try:
                for path in ('/','/healthz','/telegram'):
                    url='http://127.0.0.1:'+str(http.server_port)+path
                    with urlopen(Request(url,method='HEAD')) as response:
                        self.assertEqual(response.status,200)
                        self.assertEqual(response.read(),b'')
                        self.assertGreater(int(response.headers['Content-Length']),0)
            finally:
                http.shutdown()
                http.server_close()
