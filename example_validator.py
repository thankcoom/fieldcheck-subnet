"""Local peer ID 7 is synthetic. No subnet registration or network operations."""
import json
from league import challenge
from transport import Peer,exchange,local_send

def demo(send=local_send):
    peer=Peer(7,"fixture-only")
    rows,truth=challenge(300,"one drift")
    r=exchange(peer,send,rows,truth,"local-300",77)
    return {"source":"local demo","records":len(r["labels"]),"macro_f1":r["macro"],
            "accuracy":r["accuracy"],"class_f1":r["per_class"]}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
