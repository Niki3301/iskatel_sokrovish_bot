"""Age self-declaration for isolated PURR previews only. No DOB or ID is collected."""
from http.cookies import SimpleCookie,CookieError
from urllib.parse import urlparse
import review_web

COOK='purr_preview_18'
NOTICE='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PURR: REBIRTH — 18+</title>
<style>html{min-height:100%;background:#15121b;color:#f7ecdb;font:18px system-ui}body{margin:0;min-height:100dvh;display:grid;place-items:center;background:radial-gradient(ellipse at 42% 14%,#3e2a35,#15121b 62%)}main{box-sizing:border-box;width:min(34rem,calc(100% - 2rem));padding:clamp(1rem,5vw,2.4rem);border:1px solid #9c805c;background:#1a1721;border-radius:20px;box-shadow:0 16px 70px #08080caa}strong{font-size:clamp(2rem,8vw,3rem);color:#ffc984}h1{font:700 clamp(1.7rem,6vw,2.5rem) Georgia;color:#f3d9b2;margin:.4em 0}p{line-height:1.55}.muted{color:#d5c6bf;font-size:.86rem}button{background:#ecc58d;color:#18121a;border:0;border-radius:10px;padding:.8rem 1rem;font:700 1rem system-ui;cursor:pointer}button:focus-visible{outline:2px solid #fff;outline-offset:3px}</style>
<main><strong>18+</strong><h1>PURR: REBIRTH</h1><p>Мрачное фэнтези: стилизованные бои, темы смерти и тревожные сцены.</p>
<form action="/age-18" method="post"><button type="submit">Мне есть 18, войти</button></form>
<p class="muted">Если тебе нет 18, закрой страницу. Это предупреждение для тестовой сборки, не официальная маркировка и не проверка документов.</p></main></html>'''.encode()

class Preview18Handler(review_web.ReviewHandler):
    def accepted(self):
        try:return SimpleCookie(self.headers.get('Cookie',''))[COOK].value=='yes'
        except (KeyError,CookieError,ValueError):return False

    def do_GET(self):
        path=urlparse(self.path).path
        if not self.accepted() and path in self.GET_PATHS and path!='/healthz':
            if path=='/':return self.reply(NOTICE,html=True)
            return self.reply({'error':'confirm_18'},403)
        return super().do_GET()

    def do_POST(self):
        path=urlparse(self.path).path
        if path=='/age-18':
            if self.headers.get('Sec-Fetch-Site')=='cross-site':return self.reply({'error':'wrong_site'},403)
            secure='; Secure' if self.headers.get('X-Forwarded-Proto')=='https' else ''
            self.send_response(303);self.send_header('Location','/')
            self.send_header('Set-Cookie',COOK+'=yes; Path=/; Max-Age=2592000; HttpOnly; SameSite=Strict'+secure)
            self.send_header('Cache-Control','no-store');self.send_header('Content-Length','0');self.end_headers()
            return
        if not self.accepted() and path in ('/state','/act'):return self.reply({'error':'confirm_18'},403)
        return super().do_POST()
