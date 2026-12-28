"""FieldCheck v1. Inject a test metagraph reader and a byte transport independently."""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import subprocess
import sys
from typing import Callable
from league import MAX_BYTES, prepare, verify
from miner import reply

VERSION="fieldcheck/1"
HERE=Path(__file__).resolve().parent

@dataclass(frozen=True)
class Peer:
    uid: int
    hotkey: str

def directory(graph,netuid):
    """Accept the SDK v11 public metagraph shape. Never resolve or contact axons."""
    if type(netuid) is not int or netuid<=0 or graph.netuid!=netuid:
        raise ValueError("Invalid subnet")
    found={}
    keys=set()
    for n in graph.neurons:
        if type(n.uid) is not int or n.uid<0 or n.uid in found:
            raise ValueError("Ambiguous UID")
        if not isinstance(n.hotkey,str) or not n.hotkey.strip() or n.hotkey in keys:
            raise ValueError("Ambiguous hotkey")
        keys.add(n.hotkey)
        found[n.uid]=Peer(n.uid,n.hotkey) if n.active is True else None
    return {uid:p for uid,p in found.items() if p is not None}

def read_test_directory(client,netuid):
    """Optional read-only interface. Calling with a connected SDK client performs an RPC."""
    if client.network!="test" or type(netuid) is not int or netuid<=0:
        raise ValueError("Only a positive testnet NetUID is supported")
    return directory(client.subnets.metagraph(netuid=netuid),netuid)

def sdk_snapshot(graph,netuid):
    """Consume an existing SDK object offline. No client or wallet is constructed."""
    import bittensor as bt
    if not isinstance(graph,bt.Metagraph):
        raise ValueError("Expected SDK Metagraph")
    return directory(graph,netuid)

def encode(obj):
    payload=json.dumps(obj,allow_nan=False,separators=(',',':')).encode('utf-8')
    if len(payload)>MAX_BYTES:
        raise ValueError("Frame too large")
    return payload

def decode(payload):
    if type(payload) is not bytes or not 0<len(payload)<=MAX_BYTES:
        raise ValueError("Bad frame length")
    def distinct(pairs):
        if len(pairs)!=len(dict(pairs)):
            raise ValueError("Duplicate field")
        return dict(pairs)
    try:
        data=json.loads(payload,object_pairs_hook=distinct)
    except RecursionError as exc:
        raise ValueError("Nested frame") from exc
    if not isinstance(data,dict) or data.get("version")!=VERSION:
        raise ValueError("Bad version")
    return data

def checked_number(value):
    return type(value) in (float,int) and -10000<=value<=10000 and math.isfinite(value)

def respond(payload,uid,policy="median"):
    task=decode(payload)
    if set(task)!={"version","uid","round","rows"} or type(task["uid"]) is not int or task["uid"]!=uid:
        raise ValueError("Wrong recipient")
    rows=task['rows']
    if not isinstance(task['round'],str) or not 1<=len(task['round'])<=80:
        raise ValueError("Bad round")
    if not isinstance(rows,list) or not 10<=len(rows)<=256:
        raise ValueError("Bad row count")
    seen=set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"id","reading","unit","references"}:
            raise ValueError("Bad row")
        key=row['id']
        if not isinstance(key,str) or not 1<=len(key)<=160 or key in seen:
            raise ValueError("Bad ID")
        seen.add(key)
        refs=row['references']
        if not isinstance(refs,list) or len(refs)!=3 or not all(map(checked_number,refs)):
            raise ValueError("Bad references")
        if row['unit'] not in ('C','F') or (row['reading'] is not None and not checked_number(row['reading'])):
            raise ValueError("Bad reading")
    return encode(dict(version=VERSION,uid=uid,**reply(task,policy)))

def exchange(peer:Peer, send:Callable, rows,truth,round_id,salt):
    """Transport receives a public peer and a bounded JSON frame. No labels or keys."""
    task,lookup=prepare(round_id,rows,truth,salt)
    message=decode(send(peer,encode(dict(version=VERSION,uid=peer.uid,**task))))
    if set(message)!={"version","uid","answers","round"} or type(message["uid"]) is not int or message["uid"]!=peer.uid:
        raise ValueError("Wrong responder")
    return verify(encode(dict(round=message['round'],answers=message['answers'])),round_id,lookup,truth)

def local_send(peer,payload):
    """Launch only the shipped Python miner. Does not accept remote hostnames."""
    result=subprocess.run([sys.executable,'-B',str(HERE/'example_miner.py'),str(peer.uid)],
                          input=payload,capture_output=True,timeout=5,check=True)
    return result.stdout
