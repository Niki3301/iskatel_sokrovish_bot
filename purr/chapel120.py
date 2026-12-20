"""Private choice at the Chapel of the Tongueless Bell."""
CLUE=(9,12)
SIDE_GATE=(12,13)
ACTIONS=('chapel_ward',)
EVENTS={
    'lit':'Часовня: погасшая лампада вспыхнула. Севернее Старой арки открылся боковой проход.',
    'sealed':'Часовня: печать оставлена нетронутой. Старая арка и Северная лестница по-прежнему открыты.',
}

def is_lit(s):
    return s.get('rain76',{}).get('chapel')=='lit'

def view(s):
    return dict(state=s['rain76'].get('chapel',''),gate=SIDE_GATE)

def choose(s,a):
    r=s['rain76']
    value=a.get('value')
    if not isinstance(value,str) or value not in EVENTS:
        raise ValueError('Выбери, зажечь лампаду или сохранить печать.')
    if (s['region']!='cradle' or not s['hp'] or s.get('echo') or s.get('moon')
        or s['hunts']['run'] or r['run'] or s['embers']['lane'] is not None
        or s['bell'].get('battle') or abs(s['x']-CLUE[0])+abs(s['y']-CLUE[1])>1):
        raise ValueError('Подойди к плите у часовни в открытом мире.')
    if r.get('chapel'):
        # Safe retry, including a delayed duplicate request. No second event.
        if r['chapel']==value:return
        raise ValueError('Выбор у часовни уже записан.')
    r['chapel']=value
    s['events'].append(EVENTS[value])
