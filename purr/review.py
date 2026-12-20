"""Start a local review build with an isolated save and no external services."""
import argparse
import os
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description='Локальный запуск тестовой сборки PURR')
    p.add_argument('--port',type=int,default=8000)
    opts=p.parse_args()
    root=Path(__file__).resolve().parent
    for setting in ('DATABASE_URL','PURR_YA_SECRET','PURR_SAVE_KEY','PURR_YANDEX_ORIGIN','RENDER'):
        os.environ.pop(setting,None)
    os.environ['PURR_DB_PATH']=str(root/'review-save.db')
    import server
    from review_age110 import Preview18Handler
    with server.ThreadingHTTPServer(('127.0.0.1',opts.port),Preview18Handler) as http:
        print(f'Открой http://127.0.0.1:{http.server_port}/ в браузере этого устройства.',flush=True)
        try:http.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':main()
