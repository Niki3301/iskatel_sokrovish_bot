"""Instinct in normal wildlife combat (never in PvP or limited challenges)."""
from depths import INSTINCT, instinct_form


def allowed(s,m):
    return (s['hp']>0 and not m.get('opener') and not m.get('shade')
            and not s['hunts']['run'] and not s['watch']['raid']
            and not s['bell']['battle'] and not s['echo'] and not s.get('moon')
            and s['embers']['lane'] is None and s.get('first_night')!='danger')


def active(s,m,now):
    a=s.get('field_instinct',{})
    return (a if allowed(s,m) and a.get('zone')==s['region'] and a.get('foe')==m['id']
            and a.get('until',0)>now and a.get('left',0)>0 else None)


def start(s,m,now):
    if not allowed(s,m) or s.get('field_focus',0)!=100 or active(s,m,now):raise ValueError()
    s['field_focus']=0
    s['field_instinct']=dict(key=instinct_form(s),zone=s['region'],foe=m['id'],until=now+14,left=3)


def attack(s,m,kind,damage,now,manual):
    if not manual or not allowed(s,m):return damage
    action=active(s,m,now)
    if action:
        _,power,_,energy,heal,counter,_=INSTINCT[action['key']]
        if damage>0 and kind!='wild_finish':damage+=counter if kind=='wild_block' else power
        s['hp']=min(100,s['hp']+heal)
        # Branches now reward different decisions, not only different stats.
        hit=s['wild_hit']
        key=action['key']
        if key in ('lord','renew') and kind=='wild_block' and (hit.get('read') or hit.get('perfect')):
            energy+=6
            hit['instinct_move']='ward'
        elif key in ('shadow','anomaly') and kind=='wild_dodge' and (hit.get('read') or hit.get('perfect')):
            s['counter']=dict(foe=m['id'],until=now+5)
            s['wild_at']=max(now+2.2,s['wild_at'])
            hit['instinct_move']='echo'
        elif key in ('claw','beast') and kind=='wild_charge' and damage>0:
            s['flurry']['count']=max(2,s['flurry']['count'])
            energy+=5
            hit['instinct_move']='pounce'
        s['energy']=min(100,s['energy']+energy)
        action['left']-=1
        if not action['left']:s.pop('field_instinct',None)
    elif damage>0 or s['wild_hit'].get('perfect'):
        s['field_focus']=min(100,s.get('field_focus',0)+25)
    return damage


def defend(s,m,damage,now):
    action=active(s,m,now)
    return max(1,damage-INSTINCT[action['key']][2]) if action else damage


def view(s,now):
    a=s.get('field_instinct',{})
    m=next((m for m in s['pack'] if m['hp'] and m['id']==a.get('foe')),None) if a else None
    action=active(s,m,now) if m else None
    key=action['key'] if action else instinct_form(s)
    return dict(name=INSTINCT[key][0],aura=INSTINCT[key][-1],charge=s.get('field_focus',0),
                left=action['left'] if action else 0,until=action['until'] if action else 0,
                enabled=bool(s['hp'] and not s['hunts']['run'] and not s['watch']['raid']
                             and not s['bell']['battle'] and not s['echo'] and not s.get('moon')
                             and s.get('first_night')!='danger'))
