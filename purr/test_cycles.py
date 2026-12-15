import tempfile,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch
import server,realm,storage,cycles,watchfire

class Archive(unittest.TestCase):
    def setUp(self):
        self.s=server.migrate(server.fresh())
        self.b=self.s['bell']

    def do(self,op,**params):
        server.act(self.s,dict(kind='bell',op=op,rev=self.b['rev'],**params))

    def test_signed_old_save(self):
        s=self.s
        del s['bell']
        s.update(coins=123,name='Дождь',xp=501)
        with patch.object(server,'SAVE_KEY',b'local test'),patch.object(storage,'URL',None):
            old=server.checkpoint('a',s)['checkpoint']
            restored=server.recover('a',old)
            self.assertEqual(restored['bell']['version'],1)
            self.assertEqual(s,{k:restored[k] for k in s})
            self.assertRaises(ValueError,server.recover,'b',old)
            again=server.recover('a',server.checkpoint('a',restored)['checkpoint'])
            self.assertEqual(restored,again)

    def test_archive(self):
        for z in realm.ZONES:
            self.s['region']=z
            if z=='ancient':
                self.assertRaises(ValueError,self.do,'story',zone=z,choice=2)
                self.s['mercy_marks']=1
            self.do('story',zone=z,choice=2 if z=='ancient' else 0)
            self.assertRaises(ValueError,self.do,'story',zone=z,choice=1)
        self.assertRaises(ValueError,self.do,'end',choice=3)
        self.s['companion']=True
        self.do('end',choice=3)
        self.do('again')
        self.assertEqual(self.b['life'],2)
        self.assertEqual(cycles.traits(self.s)['health'],105)
        self.assertEqual(self.s['region'],'ascended')

    def test_rest(self):
        b=self.b
        b['seen']-=100000
        cycles.accrue(self.s)
        self.assertEqual(b['seconds'],28800)
        bank=b['bank']
        b['seen']-=3000
        self.do('claim',coins=900,xp=900)
        self.assertEqual(b['dust'],36+bank//3600)
        self.assertEqual((self.s['xp'],self.s['coins'],b['marks']),(0,0,{}))
        self.assertRaises(ValueError,self.do,'claim')
        self.assertRaises(ValueError,server.act,self.s,dict(kind='bell',op='draw',slot='armor',rev=0))

    def test_draw(self):
        self.assertEqual([len(x) for x in storage.catalog.values()],[56,58,187])
        self.assertEqual(len(set(sum(storage.catalog.values(),[]))),301)
        self.b['dust']=40
        with patch('cycles.secrets.choice',side_effect=lambda a:a[0]):
            for i in range(2):self.do('draw',slot='armor')
        self.assertEqual(len(self.b['album']),1)
        self.assertEqual(self.b['dust'],4)
        self.assertNotEqual(*[x['id'] for x in self.s['loot']])

    def test_bulk(self):
        for k in ('-1',True,{},'999'):
            self.assertRaises(ValueError,self.do,'upgrade',count=k,stat='force')
        self.do('upgrade',count='max',stat='force')
        self.assertEqual(self.b['stats']['force'],5)
        self.assertEqual(self.b['dust'],6)
        self.b['dust']=99999
        for key in cycles.STATS[1:]:
            self.do('upgrade',count='100',stat=key)
            self.assertRaises(ValueError,self.do,'upgrade',count='1',stat=key)

    def test_combat(self):
        self.do('start',mode='gold')
        self.assertRaises(ValueError,self.do,'turn',move='sweep')
        self.do('turn',move='hit',damage=100000)
        self.assertEqual(self.b['battle']['wave'],1)
        self.assertRaises(ValueError,self.do,'turn',move='hit')
        self.do('leave')
        self.assertEqual(self.s['coins'],0)
        self.b['runs']['gold']=5
        self.assertRaises(ValueError,self.do,'start',mode='gold')

    @unittest.skipIf(storage.URL,'SQLite only')
    def test_watch(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'v3.db'
            with sqlite3.connect(path) as old:
                old.execute('pragma user_version=3')
                old.execute('create table players(token text primary key,state text not null)')
                old.execute("insert into players values ('sample','{}')")
            with storage.database(path) as c,patch('watchfire.time.time',return_value=108000) as now:
                self.assertEqual(c.execute('select count(*) from players').fetchone()[0],1)
                a=dict(zone='cradle',period=10,way='dust')
                watchfire.help_region(c,self.s,a)
                self.assertRaises(ValueError,watchfire.help_region,c,self.s,a)
                p=server.migrate(server.fresh())
                p['renown']['cradle']=2
                watchfire.help_region(c,p,dict(a,way='talk'))
                self.assertEqual(watchfire.status(c,p)['score'],3)
                now.return_value+=10800
                watchfire.status(c,p)
                self.assertEqual(c.execute('select balance from region_supply').fetchone()[0],1)
                now.return_value+=10800
                for _ in range(2):watchfire.status(c,p)
                self.assertEqual(c.execute('select balance from region_supply').fetchone()[0],0)

    @unittest.skipIf(storage.URL,'SQLite only')
    def test_backup(self):
        import vault,json
        with tempfile.TemporaryDirectory() as d:
            src,copy,dst=[Path(d)/x for x in ('live.db','snapshot.db','new.db')]
            with storage.database(src) as db:
                db.execute("insert into players values ('test',?)",(json.dumps(self.s),))
                db.execute("insert into market values ('offer','test','{}',10)")
                db.execute("insert into receipts values ('txn','test','sku')")
                db.execute('drop table watches')
                db.execute('pragma user_version=3')
            vault.snapshot(src,copy)
            self.assertRaises(FileExistsError,vault.snapshot,src,copy)
            vault.restore(copy,dst)
            self.assertRaises(ValueError,vault.restore,copy,dst)
            with storage.database(dst) as db:
                self.assertEqual(json.loads(db.execute('select state from players').fetchone()[0]),self.s)
                self.assertEqual(db.execute('select seller,price from market').fetchone(),('test',10))
                self.assertEqual(db.execute('select id from receipts').fetchone(),('txn',))
                self.assertEqual(db.execute('select count(*) from item_types').fetchone(),(301,))

    def test_distant_echo(self):
        for z,(prior,value,voice) in cycles.LINKS.items():
            self.s['region']=z
            self.b['marks']={prior:1-value}
            self.assertFalse(cycles.confidant(self.s))
            self.b['marks'][prior]=value
            self.assertTrue(cycles.confidant(self.s))
            self.assertEqual(cycles.hint(self.s),voice)
