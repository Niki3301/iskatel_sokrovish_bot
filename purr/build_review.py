"""Package the complete local game without any user's saves or secrets."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from build import ASSETS, ATLAS, LEGACY

ROOT=Path(__file__).resolve().parent


def build_review(output):
    paths=({p.name for p in ROOT.glob('*.py') if not p.name.startswith('test_')
            and not p.name.endswith('_test.py')
            and p.name not in {'bench_render.py','build_review.py','compile_pack.py','smoke.py','platforms.py','performance_mobile.py'}}
           | {'index.html','ui.css','pack.js','ui.js','engine.js','client.js','practice.js','README.md','PROVERKA-090.md','CHARACTER-PACK.md','RELEASE-097.md','REVIEW-100.md','REVIEW-110.md','REVIEW-120.md','REVIEW-130.md','REVIEW-140.md','REVIEW-150.md','REVIEW-160.md','ROADMAP-150.md','ember/README.md'}
           | set(LEGACY) | (set(ASSETS)-set(ATLAS)))
    paths.update('promo/'+n for n in ('cover.png','icon.png','description.txt','combat.jpg','world.jpg','defense.jpg','dialogue.jpg','moon.jpg'))
    with ZipFile(output,'w',ZIP_DEFLATED) as z:
        for path in sorted(paths):z.write(ROOT/path,path)
        z.writestr('ЗАПУСК.txt','''Распакуй папку. Нужен Python 3.10 или новее. Дополнительные пакеты не нужны.
Запусти review.py в Python (на компьютере: python review.py, на Android: открыть review.py в Pydroid и нажать ▶).
Открой http://127.0.0.1:8000/ на том же устройстве. Игра доступна, пока работает Python.
Для остановки нажми Ctrl+C или останови скрипт. Прогресс хранится отдельно в review-save.db.
Это локальный визуальный кандидат 1.6. При входе будет предупреждение 18+. Платежи выключены; сохранения с боевого сервера не подключаются.
Что проверить: REVIEW-160.md.
Настройки → Персонажи переключают тестовый и исходный визуал. Детали в CHARACTER-PACK.md.
''')
    with ZipFile(output) as z:
        assert z.testzip() is None
        assert z.namelist()==sorted(paths)+['ЗАПУСК.txt']

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    build_review(p.parse_args().output)
