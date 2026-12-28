"""No-network artifact check. The deployment assessment only checks supplied local metadata."""
from pathlib import Path
import json
from fieldcheck import batch,compare,report
from league import run
from presentation import present

ROOT=Path(__file__).resolve().parent

def readiness(meta):
    """Report missing items. Passing these shape checks does not certify any deployment."""
    reasons=[]
    if meta.get('network')!='test':
        reasons.append('Need the public Bittensor test network')
    uid=meta.get('netuid')
    if type(uid) is not int or uid<=0:
        reasons.append('Need a non-root testnet NetUID')
    if meta.get('active') is not True:
        reasons.append('Need activation evidence')
    for key in ('registration','validator','miner','weights'):
        path=meta.get(key)
        if not isinstance(path,str) or not path.startswith('https://'):
            reasons.append('Need public evidence for '+key)
    return reasons

def verify():
    rows,truth=batch()
    observed=run()
    expected={'index.html':report(rows,truth,compare(rows,truth),28),
              'league.html':present(observed),
              'evidence.json':json.dumps(observed,indent=2,sort_keys=True)+'\n'}
    for filename,text in expected.items():
        if (ROOT/filename).read_text(encoding='utf8')!=text:
            raise ValueError('Outdated or different artifact: '+filename)
    print('Verified three artifacts and',len(observed['audit']),'round records.')
    missing=readiness(json.loads((ROOT/'deployment.json').read_text()))
    print('Deployment unverified. Public metadata gaps:',len(missing))
    for item in missing:
        print('-',item)

if __name__=='__main__':
    verify()
