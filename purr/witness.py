"""The Witness: one story per character, independent of recurring quests."""
import realm

TITLE='Тот, кто помнит твою смерть'
POINTS=((1,3),(5,4))
CLUES=(
    'У корней яблони лежит обрывок красного шарфа. Ты узнаёшь узел, хотя не помнишь, кто его завязал.',
    'Под камнем лежит бубенчик. На металле твоё имя. Изнутри доносится голос: «На этот раз попробуй вернуться сам».',
)
OPENINGS={
    0:'Лиска узнаёт узел на твоём шарфе. «В ту ночь ты отдал мне последнюю траву. Ты и сейчас не прошёл мимо».',
    1:'Лиска смотрит на твой шарф. «Ты забрал семечко себе. Но тогда, в ту ночь, ты вернулся за мной».',
}
CHOICES={
    'share':'Вы вместе повесили бубенчик над костром. Теперь, когда кто-то запаздывает, Лиска звонит, чтобы его услышали с дороги.',
    'keep':'Ты завязал бубенчик на своём шарфе. Когда он звенит, ты слышишь не чьё-то обещание, а собственное: «Я вернусь».',
}


def init(s):
    s.setdefault('witness_log',dict(stage=0,rev=0,falls=0))
    return s


def observe(s,old):
    if old['hp']>0 and s['hp']==0:
        story=s['witness_log']
        story['falls']=min(999,story['falls']+1)


def unlocked(s):
    return (s['witness_log']['falls']>0 or 'cradle' in s['village']['choices']
            or bool(s['remnants'].get('cradle')))


def calm(s):
    return (s['region']=='cradle' and s['hp']>0 and not s['hunts']['run']
            and not s.get('moon') and not s['echo'] and not s['bell']['battle']
            and s['embers']['lane'] is None
            and s.get('first_night')!='danger')


def opening(s):
    choice=s['village']['choices'].get('cradle')
    intro=OPENINGS.get(choice,'Лиска смотрит на огонь. «Ты думаешь, мы познакомились здесь. Я уже ждала тебя у этого костра».')
    if s['witness_log']['falls']:
        intro+=' «И я помню, как недавно огонь погас. Хорошо, что ты снова здесь».'
    return intro


def view(s):
    story=s['witness_log'];step=story['stage']
    zone=s['region']=='cradle'
    data=dict(title=TITLE,step=step,rev=story['rev'],open=unlocked(s),zone=zone,calm=calm(s),lines=[])
    if not data['open']:return data
    if step==0:
        data.update(point=(0,0),op='meet',lines=['Лиска ждёт у костра. Ей есть что рассказать о твоей прошлой жизни.'])
    else:
        data['lines']=[story['opening'],*CLUES[:step-1]]
        if step in (1,2):data.update(point=POINTS[step-1],op='trace')
        elif step==3:
            data.update(point=(0,0),op='finish')
            data['lines'].append('Вернись к костру. Бубенчик ещё ждёт, кому ты его доверишь.')
        else:data['lines'].append(CHOICES[story['choice']])
    return data


def act(s,a):
    story=s['witness_log'];step=story['stage']
    if (type(a.get('rev')) is not int or a['rev']!=story['rev'] or not calm(s)
        or not unlocked(s) or step>=4):raise ValueError()
    where=POINTS[step-1] if step in (1,2) else (0,0)
    op='meet' if step==0 else 'finish' if step==3 else 'trace'
    if a.get('op')!=op or not realm.near(s,*where):raise ValueError()
    if step==0:
        story['opening']=opening(s)
        text='Лиска рассказала о первой ночи. У яблони остался след.'
    elif step<3:text=CLUES[step-1]
    else:
        choice=a.get('choice')
        if choice not in ('share','keep'):raise ValueError()
        story['choice']=choice
        s['xp']+=24
        if choice=='share':s['ties']['0']=s['ties'].get('0',0)+2
        else:s['essence']+=1
        text=CHOICES[choice]
    story.update(stage=step+1,rev=story['rev']+1)
    realm.note(s,'witness','Лиска',text,{'stage':step+1,'choice':story.get('choice')})
