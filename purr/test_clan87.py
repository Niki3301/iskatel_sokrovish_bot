import json
from pathlib import Path
import tempfile
import unittest

import clan87 as clan
import server, storage, vault

class Clan(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.db=self.root/'world.db'
        self.online={}
        with storage.database(self.db) as c:
            for t in 'abc':
                s=server.migrate(dict(server.fresh(),name=t,region='cradle',x=24,y=22,inventory=[clan.MATERIAL]*6))
                self.online[t]=dict(id=s['public_id'],name=t,region='cradle',x=24,y=22)
                c.execute('INSERT INTO players VALUES (?,?)',(t,json.dumps(s)))
    def act(self,t,op,**kwargs):
        with storage.database(self.db) as c:
            c.execute('BEGIN IMMEDIATE')
            s=json.loads(c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()[0])
            group=clan.group(c,t)
            params=dict(clan=group[0],rev=group[4]) if group else {}
            params.update(kwargs)
            clan.action(c,t,s,dict(kind='clan87_'+op,**params),self.online,1)
            c.execute('UPDATE players SET state=? WHERE token=?',(json.dumps(s),t))
    def view(self,t):
        with storage.database(self.db) as c:
            s=json.loads(c.execute('SELECT state FROM players WHERE token=?',(t,)).fetchone()[0])
            return clan.view(c,t,s,self.online,1)
    def member(self):
        self.act('a','create',name='Дикий Дозор')
        self.act('a','invite',id=self.online['b']['id'])
        g=self.view('a')['group']
        self.assertIsNone(self.view('b')['group'])
        with self.assertRaises(ValueError):self.act('c','accept',clan=g['id'])
        self.act('b','accept',clan=g['id'])
        return g['id']

    def test_supply_permissions_and_repeat_rejected(self):
        gid=self.member()
        rev=self.view('b')['group']['rev']
        self.act('b','give',rev=rev)
        with self.assertRaises(ValueError):self.act('b','give',rev=rev)
        self.assertEqual(self.view('b')['herbs'],5)
        self.assertEqual(self.view('a')['group']['stock'],1)
        with self.assertRaises(ValueError):self.act('c','give',clan=gid,rev=rev+1)
        with self.assertRaises(ValueError):self.act('b','build',project='shop')
        self.act('a','role',id=self.online['b']['id'])
        self.act('b','give');self.act('b','give')
        self.act('b','build',project='shop')
        self.assertEqual(self.view('a')['group']['stock'],0)
        self.act('b','make',recipe='salve')
        self.assertEqual(self.view('b')['herbs'],2)
        with self.assertRaises(ValueError):self.act('c','make',clan=gid,rev=7,recipe='salve')

    def test_transfer_leave_and_safe_dissolution(self):
        self.member();self.act('a','give')
        with self.assertRaises(ValueError):self.act('a','disband',confirm=True)
        with self.assertRaises(ValueError):self.act('a','leave')
        self.act('a','transfer',id=self.online['b']['id'])
        self.act('a','leave')
        self.assertIsNone(self.view('a')['group'])
        self.assertEqual(self.view('b')['group']['role'],'leader')
        self.assertEqual(self.view('b')['group']['stock'],1)
        with self.assertRaises(ValueError):self.act('b','disband',confirm=False)
        self.act('b','disband',confirm=True)
        self.assertIsNone(self.view('b')['group'])

    def test_camp_keeps_only_earned_trophy_and_survives_restore(self):
        self.member()
        with storage.database(self.db) as c:
            s=json.loads(c.execute("SELECT state FROM players WHERE token='b'").fetchone()[0])
            s.update(x=0,y=0,field86={'won':['stone']})
            c.execute("UPDATE players SET state=? WHERE token='b'",(json.dumps(s),))
        self.act('b','home_build')
        self.act('b','home_build')
        self.assertEqual(self.view('b')['herbs'],4)
        with self.assertRaises(ValueError):self.act('b','home_display',trophy='runner')
        self.act('b','home_display',trophy='stone')
        self.act('b','leave')
        snap=self.root/'snap.db';vault.snapshot(self.db,snap)
        self.db=self.root/'restored.db';vault.restore(snap,self.db)
        self.assertEqual(self.view('b')['home']['trophy'],'stone')
        self.assertIsNone(self.view('b')['group'])
        self.assertFalse(self.view('c')['home']['built'])
