"""Blackwater hunt. Rules layered onto the persisted expedition state."""
START=(49,9,'У лавки Канатницы')
TITLE='Зверь из отстойника'
MODES={'hunt_solo':'Охота Пушка · соло','hunt_team':'Охота Пушка · отряд'}
POINTS=((49,13,'Влажные следы под крышей'),(46,12,'Шерсть на разбитой решётке'),
        (46,8,'Старое логово'),(48,9,'Носилки у северной лестницы'))
# Solo and team share the discovery route and reward ledger. Their fight stations
# differ: the solo catch is accessible from the same tile, team stations are not.
TEAM_STATIONS={'scout':(48,8,'Разведчик · выступ над логовом'),
               'mechanic':(45,8,'Проводник · крюк у решётки'),
               'guard':(46,9,'Страж · перед входом')}
PLAN=(('scout','track',POINTS[0]),('scout','track',POINTS[1]),
      ('guard','fight',POINTS[2]),('mechanic','rescue',POINTS[3]))
ROUNDS=(('left','dodge','Прыжок из засады'),
        ('right','block','Удар в решётку'),
        ('left','dodge','Отражённый след'))

def active(mode):
    return mode in MODES

def reverse(idx):
    return idx==2
