"""One-time trophies and deterministic Field Ward gear, saved with their source actions."""
from secrets import token_hex

TROPHIES = {
    'field': ('Жила живого дерева', 'Раскрой тайну любого региона или открой тайник Пушка'),
    'depth': ('Руда с печатью стража', 'Победи первого стража любого подземелья'),
    'raid': ('Осколок древнего рога', 'Нанеси урон Древнему зверю и дождись победы в общем рейде'),
}
SET = 'Дозор переправы'
RECIPES = {
    'field': ('armor', 'Кожа · Плащ', 3),
    'depth': ('weapon', 'Сталь · Коготь', 4),
    'raid': ('accessory', 'Оберег · Лес', 3),
}


def claim(s, key):
    """The key remains even after spending the trophy. Replays cannot refill it."""
    flags = s['village'].setdefault('trophies', {})
    if key in flags:
        return ''
    flags[key] = 'held'
    return ' · Трофей: ' + TROPHIES[key][0]


def migrate(s):
    v = s['village']
    if v['choices'] or s.get('witness_log', {}).get('sequel', {}).get('cache'):
        claim(s, 'field')
    if any(d.get('level', 0) >= 1 for d in v.get('maps', {}).values()):
        claim(s, 'depth')


def view(s):
    v = s['village']
    return [dict(key=k, name=name, slot=slot, bonus=bonus, trophy=TROPHIES[k][0],
                 source=TROPHIES[k][1], state=v.get('trophies', {}).get(k, 'missing'))
            for k, (slot, name, bonus) in RECIPES.items()]


def craft(s, key):
    v = s['village']
    if not isinstance(key, str) or key not in RECIPES or not v['levels'].get('forge'):
        raise ValueError('Нужны рецепт и построенная кузница.')
    trophies = v.get('trophies', {})
    if trophies.get(key) != 'held':
        raise ValueError('Нужен неиспользованный трофей.')
    if len(s['loot']) >= 100:
        raise ValueError('В сумке нет места для снаряжения. Трофей сохранён.')
    slot, name, bonus = RECIPES[key]
    s['loot'].append(dict(id=token_hex(8), slot=slot, name=name, set=SET,
                         rarity='Редкий', bonus=bonus, value=0, crafted=key))
    trophies[key] = 'used'
    s['craft'] += 1
    return 'Создано: ' + name + ' · ' + SET
