"""The Witness: one story per character, independent of recurring quests."""
import hearth, realm, forgepath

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


CHAPTER2='Там, где слышен звон'
BRANCHES={
    'share':dict(point=(-4,1),cache=(-2,3),place='старая переправа',
                 action='Починить сигнальный фонарь',final='Передать Лиске фитиль',
                 invite='«Вчера бубенчик услышали с другого берега. Давай оставим там свет, чтобы караваны не теряли брод».',
                 trace='Ты вправил стекло и расчистил отражатель. Фонарь виден с тропы, но без огня пока бесполезен.',
                 done='У переправы горит сигнальный фонарь. Лиска знает, что теперь путники найдут дорогу и без неё.'),
    'keep':dict(point=(4,3),cache=(5,2),place='каменный карман',
                action='Сверить эхо бубенчика',final='Сделать запись для двоих',
                invite='«Твой бубенчик звенит у камней, даже если ты его не трогаешь. Я не стану спрашивать, чей голос там. Но давай проверим, не потерялся ли кто-нибудь».',
                trace='Эхо повторило имя Лиски, а дальше — твоё. В камнях остался след прежней тропы; Лиска не станет рассказывать об этом посёлку, если ты сам её не попросишь.',
                done='Вы оставили у камней личную метку. Лиска больше не расспрашивает о голосе, но помнит, где искать тебя, если звон повторится.'),
}


def scout_available(s):
    return hearth.bonded(s) and not s['village'].get('trip') and s.get('energy',0)>=3


def sequel_view(s,story):
    branch=story['choice'];g=BRANCHES[branch];state=story.get('sequel',{});step=state.get('stage',0)
    data=dict(title=CHAPTER2,branch=branch,step=step,rev=story['rev'],intro=g['invite'],place=g['place'],
              point=(0,0) if step!=1 else g['point'],op=('second_meet','second_trace','second_close',None)[step],
              label=('Выслушать Лиску',g['action'],g['final'],'Глава завершена')[step],world=g['point'],
              lines=[g['trace']]*(step>=2)+[g['done']]*(step>=3))
    if step==1:
        data['scout']=not state.get('scouted') and scout_available(s)
        if state.get('scouted') and not state.get('cache'):
            data['cache']=g['cache']
            data['guidance']='Пушок нашёл сухой тайник рядом с тропой. Можешь забрать припасы по пути.'
    return data


def sequel_act(s,a,story):
    data=sequel_view(s,story);state=story.setdefault('sequel',dict(stage=0));step=state['stage']
    branch=story['choice'];g=BRANCHES[branch];op=a.get('op')
    if op=='second_scout' and step==1 and data.get('scout') and realm.near(s,0,0):
        realm.spend(s,'energy',3);state['scouted']=True
        text='Пушок вернулся с разведки и отметил тайник у тропы.'
    elif op=='second_cache' and data.get('cache') and realm.near(s,*data['cache']):
        state['cache']=True
        s['village']['supplies']+=2;s['village']['bond']+=1
        text='Тайник Пушка · +2 припаса, +1 дружба.'+forgepath.claim(s,'field')
    elif step<3 and op==data['op'] and realm.near(s,*data['point']):
        if step==0:text=g['invite']
        elif step==1:text=g['trace']
        else:
            text=g['done']
            s['xp']+=18
            s['ties']['0']=s['ties'].get('0',0)+1
        state['stage']+=1
    else:raise ValueError()
    story['rev']+=1
    realm.note(s,'witness','Пушок' if op in ('second_scout','second_cache') else 'Лиска',text,
               {'chapter':2,'branch':branch,'step':state['stage'],'op':op})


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
        else:
            data['lines'].append(CHOICES[story['choice']])
            data['sequel']=sequel_view(s,story)
    return data


def act(s,a):
    story=s['witness_log'];step=story['stage']
    if (type(a.get('rev')) is not int or a['rev']!=story['rev'] or not calm(s)
        or not unlocked(s)):raise ValueError()
    if step==4:return sequel_act(s,a,story)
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
