"""Offline JSON-lines peer. Input has no seed, scenario or truth field."""
import json
from statistics import median
import sys

def predict(row, policy):
    sample = row["reading"]
    if policy == "majority":
        return "clean"
    if sample is None:
        return "gap"
    if policy == "range":
        return "conflict" if not 0 <= sample <= 45 else "clean"
    if row["unit"] == "F":
        return "unit"
    refs = row["references"]
    ref = refs[0] if policy == "single" else median(refs)
    if abs(sample-ref) <= 2.5:
        return "clean"
    if abs(sample/10-ref) <= 2.5:
        return "scale"
    return "conflict"

def reply(task,policy):
    if policy not in {"majority","range","single","median","clone","skip","near"}:
        raise ValueError("Unknown policy")
    pairs=[[r["id"],predict(r,policy)] for r in task["rows"]]
    if policy=="near" and task["round"]=="trial-0":
        pairs[0][1]="clean" if pairs[0][1]!="clean" else "gap"
    if policy=="skip":
        pairs=pairs[:-1]
    return {"round":task["round"],"answers":pairs}

if __name__=="__main__":
    for line in sys.stdin:
        print(json.dumps(reply(json.loads(line),sys.argv[1]),separators=(',',':')),flush=True)
