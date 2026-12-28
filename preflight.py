"""No-network deployment and submission checks for FieldCheck. Never handles wallets."""
from datetime import datetime,timezone,timedelta
from ipaddress import ip_address
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from verify import ROOT,verify
from contextlib import redirect_stdout
from io import StringIO

ZONE=timezone(timedelta(hours=8))
DEADLINE=datetime(2027,1,19,23,59,tzinfo=ZONE)
EVIDENCE_KEYS=('registration','validator','miner','weights')

def natural(n):
    return type(n) is int and n>=0

def public_link(value):
    """Conservative URL shape check only. Does not use DNS or fetch links."""
    if not isinstance(value,str) or any(c.isspace() for c in value) or '\\' in value:
        return False
    try:
        url=urlsplit(value)
        host=(url.hostname or '').lower().rstrip('.')
        if (url.scheme!='https' or url.username is not None or url.password is not None
                or url.port not in (None,443) or not host or url.query or '%' in host):
            return False
        try:
            return ip_address(host).is_global
        except ValueError:
            return ('.' in host and host.split('.')[-1].isalpha() and
                    all(part and part.replace('-','').isalnum() for part in host.split('.'))
                    and not host.endswith(('.localhost','.internal','.test','.local','.invalid','.example'))
                    and not any(host==d or host.endswith('.'+d) for d in
                                ('example.com','example.net','example.org')))
    except ValueError:
        return False

def assess(meta,observed,now):
    if now.tzinfo is None:
        raise ValueError('Timezone required')
    required=[]
    engineering=[]
    notices=[]
    if now>=DEADLINE:
        required.append('Submission deadline reached')
    if meta.get('network')!='test':
        required.append('Public Bittensor test network not recorded')
    uid=meta.get('netuid')
    if not natural(uid) or not 0<uid<=65535:
        required.append('A valid testnet NetUID is missing')
    if meta.get('active') is not True:
        required.append('No live subnet recorded')
    for key in ('repository','walkthrough'):
        if not public_link(observed.get(key)):
            required.append('Missing or unsuitable public link for '+key)
    if not natural(observed.get('observed_netuid')) or uid!=observed.get('observed_netuid'):
        engineering.append('Observed NetUID missing or mismatched')
    if observed.get('subnet_is_active') is not True:
        engineering.append('Independent active-state evidence missing')
    if observed.get('subnet_emission_enabled') is not True:
        notices.append('Emission flag off or unknown. It does not establish active status.')
    if observed.get('validator_permit') is not True:
        engineering.append('Validator permit unverified')
    v,m=observed.get('validator_uid'),observed.get('miner_uid')
    if not natural(v) or not natural(m) or v==m:
        engineering.append('Need two distinct peer UIDs for this demonstration')
    if not natural(observed.get('accepted_responses')) or observed['accepted_responses']==0:
        engineering.append('Missing successful remote responses')
    blocks=[observed.get(k+'_block') for k in ('registration','activation','weights','observation')]
    if not all(natural(b) and b for b in blocks) or blocks!=sorted(blocks):
        engineering.append('Verify registration, activation, weights and observation block order')
    try:
        when=datetime.fromisoformat(str(observed.get('evidence_checked_at')).replace('Z','+00:00'))
        if when.tzinfo is None or when>now:
            raise ValueError
        if now-when>timedelta(hours=24):
            notices.append('Evidence is older than the internal 24-hour refresh target')
    except ValueError:
        engineering.append('Need a dated observation with explicit time zone')
    for key in EVIDENCE_KEYS:
        if not public_link(meta.get(key)):
            engineering.append('Check public supporting evidence for '+key)
    return dict(status='HOLD' if required or engineering else 'MANUAL_REVIEW',
                deadline_taipei=DEADLINE.isoformat(),submission_gaps=required,
                internal_checks=engineering,notes=notices,
                network_checked=False,award_or_submission_verified=False)

def local_checks():
    with redirect_stdout(StringIO()):
        verify()
    from example_validator import demo
    sample=demo()
    result={'report_count':3,'local_demo_rows':sample['records'],'sdk':'not installed'}
    try:
        import bittensor
    except ModuleNotFoundError as exc:
        if exc.name!='bittensor':
            raise
    else:
        from sdk_demo import demo as sdk_demo
        typed=sdk_demo()
        if sample['macro_f1']!=typed['macro_f1']:
            raise ValueError('SDK fixture and local validator disagree')
        result['sdk']=typed['sdk']
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict',action='store_true',help='exit 2 while evidence is missing')
    args=parser.parse_args()
    result=assess(json.loads((ROOT/'deployment.json').read_text()),
                  json.loads((ROOT/'public_checks.json').read_text()),datetime.now(timezone.utc))
    result['local_checks']=local_checks()
    print(json.dumps(result,indent=2))
    return 2 if args.strict and result['status']=='HOLD' else 0

if __name__=='__main__':
    raise SystemExit(main())
