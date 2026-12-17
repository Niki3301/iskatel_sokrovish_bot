import gzip,http.client,threading,unittest
import build,server

class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        threading.Thread(target=cls.http.serve_forever,daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()

    def get(self,name,**headers):
        conn=http.client.HTTPConnection('127.0.0.1',self.http.server_port,timeout=4)
        conn.request('GET','/'+name,headers=headers)
        r=conn.getresponse();data=r.read();conn.close()
        return r,data

    def test_compression(self):
        for path in ('client.js','ember/shores.js',''):
            full,body=self.get(path,**{'Accept-Encoding':'br, gzip;q=0'})
            compressed,z=self.get(path,**{'Accept-Encoding':'gzip'})
            self.assertIsNone(full.getheader('Content-Encoding'))
            self.assertEqual(compressed.getheader('Content-Encoding'),'gzip')
            self.assertEqual(gzip.decompress(z),body)
            self.assertLess(len(z),len(body))
            if not path:self.assertEqual(compressed.getheader('Cache-Control'),'no-store')

    def test_atlas_cache(self):
        for path in build.ATLAS:
            result,data=self.get(path)
            self.assertEqual(result.status,200)
            self.assertEqual(result.getheader('Content-Type'),'image/webp')
            self.assertEqual(data,build.atlas_bytes(path))
            again,body=self.get(path,**{'If-None-Match':result.getheader('ETag')})
            self.assertEqual((again.status,body),(304,b''))
        self.assertEqual(self.get('ember/hd_hero.js')[0].status,200)
        self.assertEqual(self.get('server.py')[0].status,404)
