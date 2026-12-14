"""Produce a self-contained client archive. The API stays on Render."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO

ROOT=Path(__file__).resolve().parent
def yandex():
    out=BytesIO()
    html=(ROOT/'index.html').read_text().replace('<html lang="ru">','<html lang="ru" data-platform="ya">')
    html=html.replace('<!--platform-->','<script src="/sdk.js"></script>')
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        z.writestr('index.html',html)
        for f in ('client.js','pack.js','ui.js','ui.css'):z.write(ROOT/f,f)
    return out.getvalue()

if __name__=='__main__':Path('PURR-Yandex.zip').write_bytes(yandex())
