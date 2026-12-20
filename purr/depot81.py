"""Canonical geometry for the city's east-side Depot. Reused by map and collision."""
WIDTH, HEIGHT = 14, 14
X, Y = 28, 16
GATE = (27, 20)
ENTRANCE = (28, 20)
OFFICE = (25, 22)
SITES = {
    'depot_junction': (*ENTRANCE, 'Восточные ворота'),
    'depot_platform': (33, 18, 'Сигнальный перрон'),
    'depot_underpass': (34, 25, 'Грузовой обход'),
    'depot_manifest': (39, 23, 'Запечатанный ящик'),
    'depot_office': (*OFFICE, 'Приёмщик Зола'),
}
SENTINEL = (38, 22, 'Рельсовый гончий', 38, 'railhound')
ACTIONS = ('depot81_take', 'depot81_deliver')

def geometry():
    g = {(x,y): '#' if x in (X,X+WIDTH-1) or y in (Y,Y+HEIGHT-1)
         else 'h' if y in (18,19) else 'u' if y in (24,25,26) else 'd'
         for y in range(Y,Y+HEIGHT) for x in range(X,X+WIDTH)}
    for y in range(20,24):
        for x in range(32,37):
            g[x,y]='b'
    for pos in ((30,17),(39,19),(31,26),(37,26),(40,21),(40,24)):
        g[pos]='b'
    g.update({(26,20):'p',GATE:'e',ENTRANCE:'e'})
    return g

def inside(x,y):
    return X <= x < X+WIDTH and Y <= y < Y+HEIGHT

def state(s):
    return s.setdefault('depot81', dict(found=False, cargo='none'))

def interaction(s,kind):
    run=state(s)
    if kind=='depot81_take':
        if run['cargo']!='none' or 'railhound' not in s['rain76']['won']:
            raise ValueError('Сначала отбей ящик у Рельсового гончего.')
        run['cargo']='held'
        s['events'].append('Ящик у тебя. Отнеси его Золе у Старой кузницы.')
    else:
        if run['cargo']!='held':raise ValueError('Нет груза для Золы.')
        run['cargo']='delivered'
        s['coins']+=16;s['xp']+=18
        s['events'].append('Зола принял груз · 16 монет и 18 опыта. В накладной указан путь к плотине.')
