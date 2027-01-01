"""Optional local rebuild of aggregate comparisons. Never deploy the workbook."""
import sys, json
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

def aggregate(path):
    rows=list(load_workbook(path,read_only=True,data_only=True).active.values)[1:]
    rows=[r for r in rows if str(r[1]).strip().lower()=='yes']
    def multiple(r,k):return {c.strip() for c in (r[k] or '').split(',') if c.strip()}
    def done(r):return r[7]=='Fully settled'
    def quick(r):return done(r) and r[8] in ('Same day','Within 7 days')
    def split(r):return r[6]=='In Splitwise App'
    def awkward(r):return not done(r) and r[10]=='Awkward to ask'
    def high(r):return r[11] in (4,5)
    def stats(rs):
        return dict(n=len(rs),settled=sum(map(done,rs)),quick=sum(map(quick,rs)),
                    open=sum(not done(r) for r in rs),awk=sum(map(awkward,rs)),trust=sum(map(high,rs)),
                    quiet=sum('Nothing' in multiple(r,13) for r in rs),
                    marked=sum('Paid on UPI outside the split and marked as received' in multiple(r,9) for r in rs),
                    unmarked=sum('Paid on UPI outside the split and not marked' in multiple(r,9) for r in rs))
    groups={'Group':(2,['Friends','Trip','Flatmates','Family','Colleagues','Couple']),
            'People':(3,['2','3-4','5-8','9 or more']),
            'Bill total':(4,['Under 2,000 rupees','2,000 to 10,000 rupees','10,000 to 50,000 rupees','Over 50,000 rupees']),
            'Paid upfront':(5,['I paid all','I paid part','Someone else paid']),
            'Recorded in':(6,['In Splitwise App','Another app','Notes or chat','Not recorded'])}
    report={}
    for k,(idx,values) in groups.items():
        report[k]={v:stats([r for r in rows if str(r[idx]).removesuffix('.0')==v]) for v in values}
        assert sum(val['n'] for val in report[k].values())==len(rows)
    result={'groups':report,'all':stats(rows),'split':stats([r for r in rows if split(r)]),
          'partial':stats([r for r in rows if r[7]=='Partly settled']),
          'unpaid':stats([r for r in rows if r[7]=='Not settled']),
          'open':stats([r for r in rows if not done(r)]),'quick':stats([r for r in rows if quick(r)]),
          'checks':dict(Counter(v for r in rows for v in multiple(r,12))),
          'talk':dict(Counter(v for r in rows for v in multiple(r,13))),
          'settled_time':dict(Counter(r[8] for r in rows if done(r))),
          'open_with_time':sum(bool(r[8]) for r in rows if not done(r))}
    return result

if __name__=='__main__':
    result=aggregate(sys.argv[1])
    print(json.dumps(result,ensure_ascii=False,indent=2))
