"""Fixed UTC windows for the test ladder; editions never rewrite history."""
WEEKS=4
PERIOD=WEEKS*7*86400
ANCHOR=1767225600  # 2026-01-01 00:00 UTC

def current(now):
    number=int((now-ANCHOR)//PERIOD)
    start=ANCHOR+number*PERIOD
    return dict(id=str(number),label='Сезон '+str(number+1) if number>=0 else 'Тестовый сезон',
                start=start,end=start+PERIOD)
