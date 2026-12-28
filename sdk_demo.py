"""Offline exercise using real SDK classes, dummy IDs and a fixed local subprocess."""
import json
from unittest.mock import patch
from transport import sdk_snapshot,exchange,local_send
from league import challenge

def fixture():
    import bittensor as bt
    uid=42  # Local test fixture only. Never used in a live query.
    alpha=bt.alpha(0,uid)
    peer=bt.MetagraphNeuron(uid=0,hotkey="fixture-peer",coldkey="fixture-owner",
        active=True,validator_permit=False,last_update=0,block_at_registration=0,
        rank=0.,trust=0.,consensus=0.,incentive=0.,dividends=0.,pruning_score=0.,
        emission=alpha,alpha_stake=alpha,tao_stake=bt.tao(0),total_stake=alpha,
        axon=None,identity=None,commitment=None)
    return bt.Metagraph(netuid=uid,mechid=0,name="Local fixture",symbol="",
        block=1,tempo=360,last_step=0,blocks_since_last_step=1,
        owner_hotkey="fixture-peer",owner_coldkey="fixture-owner",
        network_registered_at=0,num_uids=1,max_uids=1,price=None,moving_price=None,
        identity=None,neurons=[peer],commitments={},unregistered_commitments={},raw={})

def demo():
    with patch("socket.socket.connect",side_effect=AssertionError("offline only")), \
         patch("socket.getaddrinfo",side_effect=AssertionError("offline only")):
        import bittensor as bt
        graph=fixture()
        peer=sdk_snapshot(graph,graph.netuid)[0]
        rows,truth=challenge(300,"one drift")
        result=exchange(peer,local_send,rows,truth,"local-300",77)
        return dict(sdk=bt.__version__,source="synthetic SDK Metagraph + local process",
                    rows=len(result['labels']),accuracy=result['accuracy'],macro_f1=result['macro'],
                    live_network=False,weights_published=False)

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
