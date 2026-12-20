"""Public test world only: no production saves, imports or purchases."""
from pathlib import Path
from urllib.parse import urlparse
import os

for key in ('DATABASE_URL','PURR_YA_SECRET','PURR_SAVE_KEY','PURR_YANDEX_ORIGIN'):
    os.environ.pop(key,None)
os.environ['PURR_DB_PATH']=str(Path(__file__).with_name('review-save.db'))

import server

class ReviewHandler(server.Handler):
    GET_PATHS=frozenset(('/', '/healthz', '/world', '/arena-watch', '/arena-trials',
                         '/arena-replays', '/arena-replay'))

    def end_headers(self):
        self.send_header('X-Robots-Tag','noindex, nofollow')
        super().end_headers()

    def do_GET(self):
        path=urlparse(self.path).path
        if path not in self.GET_PATHS and path[1:] not in server.STATIC:
            return self.send_error(404)
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path not in ('/state','/act'):
            return self.send_error(404)
        return super().do_POST()

if __name__=='__main__':
    server.ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','10000'))),ReviewHandler).serve_forever()
