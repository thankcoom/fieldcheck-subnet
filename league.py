"""Deterministic local validator with JSON-lines peer transport. No wallet or network."""
from fieldcheck import batch,score
from statistics import mean
from math import fsum
from collections import defaultdict
from pathlib import Path
from random import Random
import json
import subprocess
import sys

HERE=Path(__file__).resolve().parent
SCENARIOS={"calibrated":0,"one drift":1,"two drift":2}
POLICIES=("majority","range","single","median","clone","near","skip")
MAX_BYTES=65536

def challenge(seed,scenario,size=100):
    source,truth=batch(seed,size)
    rng=Random(10000+seed)
    data=[]
    for row in source:
        refs=[round(row.reference_c+rng.uniform(-1.8,1.8)+
                    (5 if j<SCENARIOS[scenario] else 0),2) for j in range(3)]
        data.append(dict(id=row.key,reading=row.sample,unit=row.unit,references=refs))
    return data,truth

def prepare(round_id, rows, truth, salt):
    """Assign unique per-peer keys. Keep translation table on validator side."""
    rng=Random(salt)
    permutation=list(rows)
    rng.shuffle(permutation)
    lookup={}
    wire=[]
    for i,row in enumerate(permutation):
        alias=f"{round_id}/{salt}/{i}"
        lookup[alias]=row["id"]
        wire.append(dict(row,id=alias))
    if set(lookup.values())!=set(truth):
        raise ValueError("Task/reference mismatch")
    return dict(round=round_id,rows=wire),lookup

def verify(payload,expected,lookup,truth):
    if len(payload)>MAX_BYTES:
        raise ValueError("Response too large")
    message=json.loads(payload)
    if not isinstance(message,dict) or set(message)!={"round","answers"} or message["round"]!=expected:
        raise ValueError("Wrong response envelope")
    pairs=message["answers"]
    if not isinstance(pairs,list) or len(pairs)!=len(truth):
        raise ValueError("Incomplete batch")
    normalized=[]
    for pair in pairs:
        if not isinstance(pair,list) or len(pair)!=2 or type(pair[0]) is not str or pair[0] not in lookup:
            raise ValueError("Invalid peer key")
        normalized.append((lookup[pair[0]],pair[1]))
    return score(truth,normalized)

def group_outputs(metrics,fingerprints):
    """Greedy best-first clustering by canonical predictions. A 0.5% radius is a research choice."""
    groups={}
    for name in sorted(metrics,key=lambda n:(-metrics[n]["utility"],n)):
        if metrics[name]["accepted"]!=metrics[name]["rounds"]:
            continue
        fp=fingerprints[name]
        for anchor in groups:
            other=fingerprints[anchor]
            if len(fp)==len(other) and sum(x!=y for x,y in zip(fp,other))*200<=len(fp):
                groups[anchor].append(name)
                break
        else:
            groups[name]=[name]
    return groups

def allocate(metrics,groups):
    """Reward only improvement on the fixed range baseline, once per group."""
    if metrics["range"]["accepted"]!=metrics["range"]["rounds"]:
        return dict.fromkeys(metrics,0.0)
    advantage={n:max(0.0,m["utility"]-metrics["range"]["utility"]) for n,m in metrics.items()}
    total=fsum(advantage[n] for n in groups)
    weights=dict.fromkeys(metrics,0.0)
    for anchor,names in groups.items():
        group_sum=fsum(advantage[n] for n in names)
        if group_sum and total:
            for name in names:
                weights[name]=advantage[anchor]/total*advantage[name]/group_sum
    return weights

def run(seeds=range(300,310),policies=POLICIES):
    seeds=tuple(seeds)
    if not seeds or not {"range","majority"}.issubset(policies):
        raise ValueError("Missing evaluation controls")
    cases=[(s,k,*challenge(s,k)) for s in seeds for k in SCENARIOS]
    audit=[]
    metrics={}
    fingerprints={}
    for peer,name in enumerate(policies):
        packets=[prepare(f"trial-{j}",rows,truth,1000*peer+j)
                 for j,(_,_,rows,truth) in enumerate(cases)]
        wire=''.join(json.dumps(task,separators=(',',':'))+'\n' for task,_ in packets)
        # Only our fixed bundled demonstration peer runs here. No third-party code is loaded.
        try:
            p=subprocess.run([sys.executable,'-B',str(HERE/'miner.py'),name],
                             input=wire.encode(),capture_output=True,check=True,timeout=10)
            outputs=p.stdout.splitlines()
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError):
            outputs=[]
        if len(outputs)!=len(cases):
            outputs=[b'']*len(cases)
        scores=defaultdict(list)
        signature=[]
        accepted=0
        for (seed,scenario,_,truth),(task,lookup),payload in zip(cases,packets,outputs):
            entry=dict(peer=name,seed=seed,scenario=scenario,round=task['round'])
            try:
                result=verify(payload,task['round'],lookup,truth)
            except (ValueError,RecursionError) as err:
                entry.update(error=str(err),macro=0.0)
            else:
                accepted+=1
                entry.update(macro=result['macro'],accuracy=result['accuracy'],classes=result['per_class'])
                signature.extend(v for _,v in sorted(result['labels'].items()))
            audit.append(entry)
            scores[scenario].append(entry['macro'])
        scenario_mean={k:mean(v) for k,v in scores.items()}
        # Fixed 50/50 expected and worst-condition performance. Rejected rounds score zero.
        utility=(mean(scenario_mean.values())+min(scenario_mean.values()))/2
        metrics[name]=dict(scenarios=scenario_mean,utility=utility,rounds=len(cases),accepted=accepted)
        fingerprints[name]=tuple(signature)
    groups=group_outputs(metrics,fingerprints)
    return dict(groups=groups,seeds=list(seeds),rows_per_round=100,metrics=metrics,
                shares=allocate(metrics,groups),audit=audit)

if __name__=='__main__':
    result=run()
    for name,m in result['metrics'].items():
        print(name,m['accepted'],*[f'{x:.4f}' for x in m['scenarios'].values()],
              f"utility={m['utility']:.4f} share={result['shares'][name]:.4f}")
    (HERE/'evidence.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
