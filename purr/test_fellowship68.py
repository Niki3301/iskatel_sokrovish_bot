import json
from pathlib import Path
import tempfile
import unittest

import fellowship
import realm
import server
import storage
import vault


@unittest.skipIf(storage.URL,'SQLite only')
class FellowshipTest(unittest.TestCase):
    def test_group_scope_replays_payout_and_export(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            db=folder/'source.db'
            with storage.database(db) as c:
                a,b,x=[server.migrate(server.fresh()) for _ in range(3)]
                for t,s in zip(('a','b','x'),(a,b,x)):
                    c.execute('INSERT INTO players VALUES (?,?)',(t,json.dumps(s)))
                online={k:server.public_player(k,s) for k,s in zip(('a','b','x'),(a,b,x))}
                def do(t,s,kind,now=100,**data):
                    fellowship.action(c,t,s,dict(kind=kind,**data),online,now,server.migrate,realm.note)
                do('a',a,'party_invite',id=b['public_id'])
                with self.assertRaises(ValueError):
                    do('b',b,'party_accept',now=161,id=a['public_id'])
                do('b',b,'party_accept',id=a['public_id'])
                with self.assertRaises(ValueError):
                    do('b',b,'party_trail_start')
                do('a',a,'party_trail_start')
                run=fellowship.group(c,'a')[1]
                self.assertEqual(fellowship.view(c,'x',x,online,100)['size'],0)
                with self.assertRaises(ValueError):
                    do('x',x,'party_trail_mark',run=run,step=0)
                with self.assertRaises(ValueError):
                    do('a',a,'party_invite',id=x['public_id'])
                for repetition in range(2):
                    for step,(u,v,_) in enumerate(fellowship.TRAIL):
                        a.update(x=u,y=v)
                        c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(a),'a'))
                        b.update(x=u+2,y=v)
                        c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(b),'b'))
                        do('a',a,'party_trail_mark',run=run,step=step)
                        with self.assertRaises(ValueError):
                            do('b',b,'party_trail_mark',run=run,step=step)
                        b.update(x=u,y=v)
                        do('b',b,'party_trail_mark',run=run,step=step)
                        c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(b),'b'))
                        a=server.migrate(json.loads(c.execute("SELECT state FROM players WHERE token='a'").fetchone()[0]))
                        with self.assertRaises(ValueError):
                            do('b',b,'party_trail_mark',run=run,step=step)
                    self.assertTrue(fellowship.view(c,'a',a,online,100)['trail']['done'])
                    self.assertEqual((a['xp'],b['xp']), (18,18))
                    self.assertEqual((a['village']['supplies'],b['village']['supplies']), (8,8))
                    if repetition==0:
                        a.update(x=0,y=0)
                        do('a',a,'party_trail_start')
                        run=fellowship.group(c,'a')[1]
            snapshot=folder/'snapshot.db'
            restored=folder/'restored.db'
            vault.snapshot(db,snapshot)
            vault.restore(snapshot,restored)
            with storage.database(restored) as c:
                p=fellowship.view(c,'a',a,{},200)
                self.assertTrue(p['trail']['done'])
                self.assertEqual(p['size'],2)
                self.assertFalse(p['members'][1]['online'])
