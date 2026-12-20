"""Production paths, real tactical turns and transactional daily dispatch receipts."""
import json
import time
import unittest
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import Request, urlopen

import chapel120
import patrol140 as dispatch
import raincity
import server
import storage
import terrain
from test_raincity import safe_move

class Patrol140(unittest.TestCase):
    def fresh(self):
        s=server.migrate(server.fresh())
        # Keep the live world stationary while performing many steps instantly.
        # Combat effects, movement validation, checks and rewards remain real.
        s['wild_at']=time.time()+3600
        return s

    def walk(self,s,dest):
        start=(s['x'],s['y'])
        found={start:None};pending=deque([start])
        while pending:
            x,y=pending.popleft()
            if (x,y)==dest:break
            for point in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if point in found or max(map(abs,point))>52 or terrain.blocked(
                    'cradle',*point,s['rain76']['gate'],chapel_lit=chapel120.is_lit(s)):
                    continue
                found[point]=x,y
                pending.append(point)
        if dest not in found:self.fail('No physical path to '+repr(dest))
        path=[dest]
        while found[path[-1]] is not None:path.append(found[path[-1]])
        path.reverse()
        for (x,y),(a,b) in zip(path,path[1:]):server.act(s,dict(kind='move',dx=a-x,dy=b-y))
        return path

    def hunt(self,s,choice):
        for previous in s['pack']:
            if previous.get('species')==dispatch.WILD and not previous['hp']:
                previous['respawn']=0
                s['wild_at']=0
                server.act(s,dict(kind='prowl'))
                s['wild_at']=time.time()+3600
                break
        self.walk(s,dispatch.CAMP[:2])
        m=next(m for m in s['pack'] if m.get('species')==dispatch.WILD)
        self.walk(s,(m['x'],m['y']))
        for _ in range(10):
            if not m['hp']:self.fail('Target died before intended resolution')
            if m['hp']*2<=m['max'] and choice=='spare':k='wild_spare'
            elif m['hp']*4<=m['max'] and choice=='kill':k='wild_finish'
            else:k='wild_assist' if choice=='spare' else 'wild_strike'
            s['timers'].pop('wild',None)
            server.act(s,dict(kind=k,foe=m['id'],turn=m['turn']))
            if not m['hp']:break
        else:self.fail('Hunt did not actually finish')
        return m['id']

    def city(self,s,practice=False,tagged=True):
        self.walk(s,dispatch.SENTRY[:2])
        before=s['coins'],s['xp']
        server.act(s,dict(kind='rain_engage',foe=dispatch.FOE,practice=practice))
        m=s['rain76']['run']
        self.assertEqual('dispatch140' in m,tagged)
        for _ in range(26):
            server.act(s,dict(kind='rain_turn',run=m['id'],rev=m['rev'],move=safe_move(m)))
            if m['result']:break
        self.assertEqual(m['result'],'won')
        if practice:self.assertEqual((s['coins'],s['xp']),before)
        server.act(s,dict(kind='rain_leave',run=m['id'],rev=m['rev']))
        return m['id']

    def begin(self,s,choice):
        self.walk(s,dispatch.ISSUER[:2])
        e=dispatch.state(s)
        a=dict(kind='patrol140_accept',choice=choice,serial=e['serial'])
        server.act(s,a)
        with self.assertRaises(ValueError):server.act(s,a)

    def complete_route(self,s,choice,ward,practice=False):
        self.begin(s,choice)
        animal=self.hunt(s,choice)
        self.assertEqual(dispatch.active(s)['animal'],animal)
        self.assertEqual(dispatch.active(s)['phase'],'chapel')
        s=server.migrate(json.loads(json.dumps(s)))
        self.walk(s,dispatch.CHAPEL[:2])
        self.assertEqual(dispatch.active(s)['phase'],'sentry')
        if not s['rain76']['chapel']:server.act(s,dict(kind='chapel_ward',value=ward))
        if ward=='sealed':
            self.walk(s,raincity.WEST)
            self.assertIn('Старая арка',s['rain76']['entries'])
        m=self.city(s,practice=practice)
        self.assertEqual(dispatch.active(s)['bout'],m)
        if ward=='lit':self.assertIn('Боковой проход часовни',s['rain76']['entries'])
        self.walk(s,dispatch.HANDOFF[:2])
        r=dispatch.active(s)
        return s,dict(kind='patrol140_deliver',id=r['id'],rev=r['rev'])

    def test_two_modes_old_saves_and_replay_no_second_payment(self):
        first=self.fresh()
        del first['patrol140']                 # prior build shape
        first,a=self.complete_route(first,'spare','lit')
        other,b=self.complete_route(self.fresh(),'kill','sealed')
        for s,claim in ((first,a),(other,b)):
            self.assertEqual(s['quest'],'new')
            self.assertFalse(s.get('lantern94',{}).get('outcome'))
            old=s['coins'],s['xp']
            server.act(s,claim)
            server.act(s,claim)
            self.assertEqual((s['coins']-old[0],s['xp']-old[1]),(8,10))
            self.assertTrue(dispatch.state(s)['last']['paid'])
        first,rematch=self.complete_route(first,'kill','lit',practice=True)
        old=first['coins'],first['xp']
        server.act(first,rematch)
        self.assertFalse(dispatch.state(first)['last']['paid'])
        self.assertEqual((first['coins'],first['xp']),old)
        self.assertEqual(dispatch.SENTRY[:2],raincity.FOES[dispatch.FOE][:2])

    def test_cannot_jump_phases_or_credit_early_victory(self):
        s=self.fresh()
        with self.assertRaises(ValueError):
            server.act(s,dict(kind='patrol140_accept',serial=0,choice='spare'))
        self.begin(s,'spare')
        self.walk(s,dispatch.CHAPEL[:2])
        self.city(s,tagged=False)
        self.assertEqual(dispatch.active(s)['phase'],'hunt')
        self.hunt(s,'kill')                     # actual wrong resolution
        self.assertEqual(dispatch.active(s)['phase'],'hunt')
        self.walk(s,dispatch.HANDOFF[:2])
        r=dispatch.active(s)
        with self.assertRaises(ValueError):
            server.act(s,dict(kind='patrol140_deliver',id=r['id'],rev=r['rev']))

    @contextmanager
    def listener(self,port=0):
        with server.ThreadingHTTPServer(('127.0.0.1',port),server.Handler) as h:
            Thread(target=h.serve_forever,daemon=True).start()
            try:yield h.server_port
            finally:h.shutdown()

    def test_http_restart_and_parallel_retry_has_one_database_receipt(self):
        self.assertFalse(storage.URL)
        with TemporaryDirectory() as tmp:
            old=server.DB
            server.DB=Path(tmp)/'patrol140.sqlite'
            self.addCleanup(setattr,server,'DB',old)
            token='p140-fixture'
            s,claim=self.complete_route(self.fresh(),'spare','sealed')
            with server.db() as c:
                c.execute('INSERT INTO players VALUES (?,?)',(token,json.dumps(s)))
            def post(port,path,a):
                req=Request('http://127.0.0.1:'+str(port)+path, data=json.dumps(a).encode(),
                            headers={'Content-Type':'application/json','Cookie':'purr='+token})
                with urlopen(req,timeout=10) as response:return json.loads(response.read())
            with self.listener() as port:
                self.assertEqual(post(port,'/state',{})['dispatch140']['active']['phase'],'deliver')
            with self.listener(port) as port:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    results=list(pool.map(lambda _:post(port,'/act',claim),range(2)))
                for result in results:
                    self.assertEqual(result['coins']-s['coins'],8)
                    self.assertTrue(result['dispatch140']['last']['paid'])
                after=post(port,'/state',{})
                self.assertIsNone(after['dispatch140']['active'])
            with server.db() as c:
                papers=c.execute('SELECT details FROM history WHERE actor=?',(s['public_id'],)).fetchall()
                receipts=[json.loads(row[0]) for row in papers if json.loads(row[0])['kind']=='patrol140']
                self.assertEqual(len(receipts),1)

if __name__=='__main__':unittest.main()
