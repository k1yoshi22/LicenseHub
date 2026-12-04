"""Use true GitHub Project status-change export, not issue opened/closed dates.
Expected CSV columns: issue, status, entered_at (UTC ISO), left_at (UTC ISO).
Status convention: Backlog, Ready, In Progress, Review, Done.
"""
import csv,sys,datetime,statistics,collections
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('status_history.csv')
if not path.exists():
 print('No status_history.csv: actual cycle time and CFD cannot be calculated.');sys.exit(2)
rows=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
if not rows:sys.exit('Empty export')
parse=lambda s:datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
items=collections.defaultdict(list)
for row in rows:
 for key in ['issue','status','entered_at','left_at']:
  if not row.get(key):sys.exit('Missing value: '+key)
 items[row['issue']].append(row)
cycles=[]
for issue,events in items.items():
 starts=[parse(r['entered_at']) for r in events if r['status']=='In Progress']
 ends=[parse(r['entered_at']) for r in events if r['status']=='Done']
 if starts and ends and min(ends)>=min(starts):cycles.append((issue,(min(ends)-min(starts)).total_seconds()/86400))
print('Completed with valid stage transitions:',len(cycles))
if cycles:print('Mean days',statistics.mean(v for k,v in cycles),'P85 days',np.percentile([v for k,v in cycles],85))
start=min(parse(r['entered_at']).date() for r in rows);end=max(parse(r['left_at']).date() for r in rows)
dates=[start+datetime.timedelta(days=i) for i in range((end-start).days+1)]
statuses=['Backlog','Ready','In Progress','Review','Done']
counts={k:[] for k in statuses}
for d in dates:
 moment=datetime.datetime.combine(d,datetime.time(12),tzinfo=datetime.timezone.utc)
 for status in statuses:
  counts[status].append(sum(parse(r['entered_at'])<=moment<parse(r['left_at']) and r['status']==status for r in rows))
plt.figure(figsize=(10,5));plt.stackplot(dates,*[counts[s] for s in statuses],labels=statuses);plt.legend(loc='upper left');plt.title('CFD from true status timestamps');plt.tight_layout();plt.savefig('cfd_real.png',dpi=160)
