"""Two fictional decisions. Run with Python 3. No installation, network or data files."""
from collections import namedtuple
Event = namedtuple('Event', 'filed effective author action')
# Dates are days in a single fictional year. The transfer is supplied separately.
april = [Event('04-01','04-01','Ines','approve'),
         Event('04-12','04-12','Paul','withdraw'),
         Event('04-20','04-20','Ines','restore')]
october = [Event('10-10','10-10','Greta','restore'),
           Event('10-18','09-10','Greta','withdraw')]
def owner_on(day):
    return 'Ines' if day < '04-10' else 'Paul'
def decision(events,owner):
    valid=[e for e in events if e.author==owner(e.effective)]
    if not valid:
        return 'review'
    day=max(e.effective for e in valid)
    states={e.action for e in valid if e.effective==day}
    return states.pop() if len(states)==1 else 'review'

def expect(ok,what):
    if not ok:
        raise SystemExit('FAILED: '+what)
if __name__=='__main__':
    for name,events,owner,want in [('April',april,owner_on,'withdraw'),('October',october,lambda day:'Greta','restore')]:
        result=decision(events,owner)
        print(name, 'latest filing:',max(events,key=lambda e:e.filed).action,'with rules:',result)
        expect(result==want,name)
    expect(decision([],owner_on)=='review','empty history')
    expect(decision(april+[Event('04-13','04-12','Paul','restore')],owner_on)=='review','same-day conflict')
    print('Two examples and two review checks passed. Only these fictional rules are covered.')
