"""Optional, local drills using Dojo rules and a separate persisted attempt."""
import dojo

POINT=(11,14)
ACTIONS=('arch_weapon_start','arch_weapon_turn','arch_weapon_leave')
DRILLS={
    'claws':dict(label='Когти · войти в окно',position=(2,4),pattern=('open','open','sweep'),
                 steps=('right','flurry','brace'),guide=(
                     'Сторож открыт. Сократи дистанцию на одну клетку.',
                     'Ты вплотную, сторож ещё открыт. Проведи Рваную серию.',
                     'После серии нельзя атаковать. Блок сгладит широкий взмах.'),
                 lesson='Когти бьют серией только вблизи и на открытом ходу. Затем укройся, пока восстанавливаешься.',
                 done='Серия нанесла 11 урона; блок погасил половину ответного взмаха.'),
    'chain':dict(label='Цепь · управлять дистанцией',position=(1,4),pattern=('open','lunge'),
                 steps=('hook','left'),guide=(
                     'Сторож открыт на расстоянии трёх клеток. Подтяни его зацепом.',
                     'Теперь он вплотную и целится в твою клетку. Сойди на шаг влево.'),
                 lesson='Цепь сокращает дистанцию без урона. Следи за ответным выпадом: противник уже рядом.',
                 done='Цепь подтянула цель с трёх клеток до одной. Ты вышел из выпада без урона.'),
    'hammer':dict(label='Молот · сбить выпад',position=(3,4),pattern=('open','lunge'),
                  steps=('windup','slam'),guide=(
                      'Пока сторож открыт, подними молот. Это отдельный ход.',
                      'Сторож рядом и готовит прямой выпад. Обрушь молот, не меняя клетку.'),
                  lesson='Молот требует подготовки. Вблизи перебивает выпад, но широкий взмах или дальний выпад сорвёт замах.',
                  done='Тяжёлый удар нанёс 15 урона и остановил выпад.'),
}


def near(s):
    return s.get('region')=='cradle' and abs(s['x']-POINT[0])+abs(s['y']-POINT[1])<=1


def accessible(s):
    return near(s) and s['hp']>0 and not (
        s.get('echo') or s.get('moon') or s.get('hunts',{}).get('run') or
        s.get('bell',{}).get('battle') or s.get('embers',{}).get('lane') is not None or
        s.get('rain76',{}).get('run')
    )


def reject(reason):
    raise ValueError('Оружейная проба: '+reason)


def action(s,a):
    k=a['kind']
    attempt=s.get('arch_weapon_run')
    r=attempt['battle'] if attempt else None
    if r is not None:
        if a.get('run')!=r['id'] or type(a.get('rev')) is not int or a['rev']!=r['rev']:
            reject('Ход уже изменился. Открой пробу снова.')
    elif 'run' in a or 'rev' in a:
        reject('Эта попытка уже закрыта.')
    if k=='arch_weapon_leave':
        if not r:reject('Нет начатой попытки.')
        s.pop('arch_weapon_run')
        return
    if not accessible(s):
        reject('Подойди к Старой арке вне боя.')
    if k=='arch_weapon_start':
        key=a.get('kit')
        if not isinstance(key,str) or key not in DRILLS:reject('Выбери одно из трёх оружий.')
        case=DRILLS[key]
        battle=dojo.start(dojo.KITS[key]['base'],key)
        battle.update(player=case['position'][0],rival=case['position'][1],
                      pattern=case['pattern'],max_turns=8)
        s['arch_weapon_run']=dict(battle=battle,status='active')
        return
    if k!='arch_weapon_turn' or not r or attempt['status']!='active':
        reject('Начни или повтори пробу.')
    case=DRILLS[r['kit']]
    move=a.get('action')
    if not isinstance(move,str) or not dojo.allowed(r,move):
        reject('Этот приём сейчас недоступен.')
    expected=case['steps'][r['rev']]
    dojo.turn(r,move)
    if move!=expected or r['result']=='loss':
        attempt['status']='retry'
    elif r['rev']==len(case['steps']):
        attempt['status']='passed'
        done=s.setdefault('arch_weapon_done',[])
        if r['kit'] not in done:done.append(r['kit'])


def view(s):
    close=near(s)
    ready=accessible(s)
    result=dict(near=close,accessible=ready,point=POINT,
                completed=[k for k in DRILLS if k in s.get('arch_weapon_done',[])],
                drills=[dict(key=k,label=d['label'],lesson=d['lesson'],base=dojo.KITS[k]['base']) for k,d in DRILLS.items()],
                run=None)
    attempt=s.get('arch_weapon_run')
    if close and attempt:
        r=attempt['battle']
        case=DRILLS[r['kit']]
        status=attempt['status']
        result['run']=dict(dojo.match_view(r),status=status,total=len(case['steps']),
                           guide=case['guide'][r['rev']] if status=='active' else '',
                           done=case['done'] if status=='passed' else '',
                           label=case['label'])
    return result
