"""Preset-only weekly and code trials. They never update the live ladder."""
import json
import re
from secrets import token_hex
import dojo

WEEK=7*86400
MONDAY=4*86400
KEEP=14*86400
MAX_CODES=8
MODES=('trial89_publish','trial89_start','trial89_turn','trial89_leave')
MAPS={
    'ring':('Открытый круг',(0,6),(1,4)),
    'bridge':('Узкий мост',(1,5),(2,4)),
    'terrace':('Край террасы',(0,5),(1,3)),
}
RIVALS={
    'mentor':('Дозорный',('lunge','sweep','open','lunge','open','sweep'),24),
    'hunter':('Загонщик',('lunge','lunge','open','sweep','open','lunge'),27),
    'warden':('Сторож',('sweep','open','sweep','lunge','open','lunge'),30),
}
LIMITS=(12,15,18)
WEEKLY=(
    dict(map='bridge',rival='mentor',style='guard',limit=15),
    dict(map='ring',rival='hunter',style='predator',limit=12),
    dict(map='terrace',rival='warden',style='echo',limit=18),
)

def fail(reason):
    raise ValueError('Испытание: '+reason)

def window(now):
    n=int((now-MONDAY)//WEEK)
    start=MONDAY+n*WEEK
    return dict(id=n,start=start,end=start+WEEK,settings=WEEKLY[n%len(WEEKLY)])

def presets(a):
    choices={'map':MAPS,'rival':RIVALS,'style':dojo.STYLES}
    out={}
    for key,options in choices.items():
        v=a.get(key)
        if not isinstance(v,str) or v not in options:fail('Выбери карту, соперника и стиль из списка.')
        out[key]=v
    limit=a.get('limit')
    if type(limit)!=int or limit not in LIMITS:fail('Недоступный лимит ходов.')
    return dict(out,limit=limit)

def setup(cfg,kind,week=None,code=None):
    _,bounds,(p,e)=MAPS[cfg['map']]
    _,pattern,hp=RIVALS[cfg['rival']]
    r=dojo.start(cfg['style'])
    r.update(bounds=bounds,player=p,rival=e,pattern=pattern,enemy_hp=hp,max_enemy_hp=hp,
             max_turns=cfg['limit'],kind=kind,week=week,code=code,settings=cfg)
    return r

def code_settings(c,code,now):
    if not isinstance(code,str) or not re.fullmatch('[a-f0-9]{10}',code):return None
    row=c.execute('SELECT settings FROM trial89_codes WHERE id=? AND expires>?',(code,now)).fetchone()
    return json.loads(row[0]) if row else None

def view(c,t,s,now):
    w=window(now)
    row=c.execute('SELECT turns,hp FROM trial89_results WHERE week=? AND actor=?',(w['id'],t)).fetchone()
    leaders=c.execute('''SELECT name,turns,hp FROM trial89_results WHERE week=?
           ORDER BY turns ASC,hp DESC,actor LIMIT 10''',(w['id'],)).fetchall()
    own=c.execute('SELECT id,settings,expires FROM trial89_codes WHERE creator=? AND expires>? ORDER BY expires DESC LIMIT ?',
                  (t,now,MAX_CODES)).fetchall()
    return dict(week=w,personal=dict(turns=row[0],hp=row[1]) if row else None,
                leaders=[dict(name=n,turns=turns,hp=hp) for n,turns,hp in leaders],
                codes=[dict(id=id,settings=json.loads(blob),expires=expires) for id,blob,expires in own],
                maps={k:v[0] for k,v in MAPS.items()},rivals={k:v[0] for k,v in RIVALS.items()},
                styles=dojo.STYLES,limits=LIMITS,run=dojo.match_view(s.get('trial89_run')))

def action(c,t,s,a,now):
    k=a['kind']
    r=s.get('trial89_run')
    if k=='trial89_publish':
        cfg=presets(a);blob=json.dumps(cfg,separators=(',',':'))
        if c.execute('SELECT 1 FROM trial89_codes WHERE creator=? AND settings=? AND expires>?',(t,blob,now)).fetchone():
            return  # same preset during its lifespan yields the same code
        if c.execute('SELECT COUNT(*) FROM trial89_codes WHERE creator=? AND expires>?',(t,now)).fetchone()[0]>=MAX_CODES:
            fail('У тебя уже есть восемь действующих кодов.')
        for (old,) in c.execute('SELECT id FROM trial89_codes WHERE expires<=? ORDER BY expires LIMIT 12',(now,)).fetchall():
            c.execute('DELETE FROM trial89_codes WHERE id=?',(old,))
        c.execute('INSERT INTO trial89_codes VALUES (?,?,?,?)',(token_hex(5),t,blob,now+KEEP))
        return
    if k=='trial89_start':
        if r and not r['result']:fail('Закончи текущую попытку или сбрось её.')
        if a.get('mode')=='weekly':
            w=window(now)
            s['trial89_run']=setup(w['settings'],'weekly',week=w['id'])
        elif a.get('mode')=='code':
            code=a.get('code');cfg=code_settings(c,code,now)
            if not cfg:fail('Код не найден или срок действия вышел.')
            s['trial89_run']=setup(cfg,'code',code=code)
        else:fail('Выбери неделю или код.')
        return
    if not r or a.get('run')!=r['id'] or type(a.get('rev'))!=int or a['rev']!=r['rev']:
        fail('Ход уже изменился.')
    if k=='trial89_leave':
        s.pop('trial89_run')
        return
    if k!='trial89_turn':fail('Действие недоступно.')
    dojo.turn(r,a.get('action'))
    if r['result']=='win' and r['kind']=='weekly':
        c.execute('''INSERT INTO trial89_results VALUES (?,?,?,?,?) ON CONFLICT(week,actor) DO UPDATE SET
          name=excluded.name,turns=excluded.turns,hp=excluded.hp
          WHERE excluded.turns<trial89_results.turns OR
          (excluded.turns=trial89_results.turns AND excluded.hp>trial89_results.hp)''',
                  (r['week'],t,s['name'],r['rev'],r['hp']))
