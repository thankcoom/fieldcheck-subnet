"""Opt-in anonymous read. Only the official public test endpoint is accepted."""
from datetime import datetime,timezone
from decimal import Decimal
import argparse
import json
import signal

ENDPOINT='wss://test.finney.opentensor.ai:443'
FIELDS={'StartCallDelay':'activation_delay_blocks','NetworkRateLimit':'network_rate_limit_blocks',
        'NetworkMinLockCost':'minimum_registration_rao','TotalNetworks':'total_networks'}

def uint(n):
    if type(n) is not int or n<0:
        raise ValueError("Expected a non-negative integer from chain")
    return n

def snapshot(client):
    if client.network!='test' or client.endpoint!=ENDPOINT:
        raise ValueError("Refusing endpoint outside public testnet")
    number=uint(client.finalized_block)
    if number==0:
        raise ValueError("Finalized height missing")
    view=client.at(number)
    price=view.subnets.subnet_registration_cost()
    if price.netuid!=0:
        raise ValueError("Unexpected currency for subnet registration")
    raw=uint(price.rao)
    result=dict(network='test',endpoint=ENDPOINT,finalized_block=number,
                registration_cost_rao=raw,
                registration_cost_test_tao=format(Decimal(raw)/Decimal(10**9),'.9f'),
                scope='Subnet registration only. Excludes fees, peer registration and stake.')
    for name,field in FIELDS.items():
        result[field]=uint(client.query(('SubtensorModule',name),block=number))
    timestamp=uint(client.query(('Timestamp','Now'),block=number))
    result['block_time_utc']=datetime.fromtimestamp(timestamp/1000,tz=timezone.utc).isoformat()
    result['read_at_utc']=datetime.now(timezone.utc).isoformat()
    return result

def read_live():
    import bittensor as bt
    # No signer, wallet, write API, custom RPC endpoint or mainnet fallback.
    client=bt.Subtensor(network='test',fallback_endpoints=[],archive_endpoints=[],retry_forever=False)
    try:
        result=snapshot(client)
        result['sdk']=bt.__version__
        return result
    finally:
        client.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',help='Query the public test network')
    args=parser.parse_args()
    if not args.live:
        parser.exit(0,'Offline by default. Add --live to request an anonymous public testnet read.\n')
    if hasattr(signal,'alarm'):
        signal.alarm(55)
    print(json.dumps(read_live(),indent=2))
