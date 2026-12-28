"""FieldCheck. Offline quality lab for environmental sensor imports."""
from collections import Counter
from math import fsum
from typing import NamedTuple, Optional
from random import Random
from pathlib import Path
import argparse

LABELS = ("clean", "unit", "scale", "gap", "conflict")

class Row(NamedTuple):
    key: str
    reference_c: int
    sample: Optional[float]
    unit: str

def batch(seed=28, size=40):
    if type(size) is not int or not 10 <= size <= 5000:
        raise ValueError("Expected 10 to 5000 observations")
    rng = Random(seed)
    records, truth = [], {}
    order = ["clean"] * (size-4*(size//10)) + list(LABELS[1:])*(size//10)
    rng.shuffle(order)
    for n,label in enumerate(order,1):
        ref = rng.randint(7,29)
        actual = ref + rng.choice((-1,0,1))
        sample,unit = {
            "clean": (actual,"C"),
            "unit": (round(actual*1.8+32,1),"F"),
            "scale": (actual*10,"C"),
            "gap": (None,"C"),
            "conflict": (ref+rng.choice((-7,7)),"C")
        }[label]
        key = f"obs-{n:04d}"
        records.append(Row(key,ref,sample,unit))
        truth[key] = label
    return tuple(records), truth

def inspect(row):
    if row.sample is None:
        return "gap"
    if row.unit == "F":
        return "unit"
    if abs(row.sample-row.reference_c)<=2:
        return "clean"
    if abs(row.sample/10-row.reference_c)<=2:
        return "scale"
    return "conflict"

def submit(rows,classify):
    return [(row.key,classify(row)) for row in rows]

def score(truth,answers):
    if not isinstance(answers,list) or len(answers)!=len(truth):
        raise ValueError("Expected one label per row")
    labels={}
    for pair in answers:
        if not isinstance(pair,(tuple,list)) or len(pair)!=2:
            raise ValueError("Bad answer shape")
        key,label=pair
        if type(key) is not str or key not in truth or key in labels:
            raise ValueError("Bad or repeated key")
        if type(label) is not str or label not in LABELS:
            raise ValueError("Unknown label")
        labels[key]=label
    true=Counter(truth.values())
    pred=Counter(labels.values())
    hit=Counter(label for key,label in labels.items() if truth[key]==label)
    if any(true[tag]==0 for tag in LABELS):
        raise ValueError("Missing reference class")
    per_class={tag:2*hit[tag]/(true[tag]+pred[tag]) for tag in LABELS}
    return dict(accuracy=sum(hit.values())/len(labels),macro=fsum(per_class.values())/len(LABELS),
                per_class=per_class,labels=labels)

def compare(rows,truth):
    methods={"Always clean":lambda row:"clean",
             "Range check":lambda row:"gap" if row.sample is None else
                "conflict" if row.sample>45 or row.sample<0 else "clean",
             "Paired sensor":inspect}
    return {name:score(truth,submit(rows,fn)) for name,fn in methods.items()}

def drift(rows,offset=5):
    return tuple(r._replace(reference_c=r.reference_c+offset) for r in rows)

def report(rows,truth,results,seed):
    cards=[]
    for name,r in results.items():
        bars=''.join(f'<p>{tag} <meter min="0" max="1" value="{v}"></meter> {v:.0%}</p>'
                     for tag,v in r["per_class"].items())
        cards.append(f'<article><b>{name}</b><h2>{r["macro"]:.1%}</h2>Macro F1 · accuracy {r["accuracy"]:.1%}{bars}</article>')
    table=[]
    for row in rows:
        expected=truth[row.key]
        cells=''.join(f'<td class="{ "ok" if expected==r["labels"][row.key] else "miss" }">{r["labels"][row.key]}</td>'
                      for r in results.values())
        table.append(f'<tr data-tag="{expected}"><td>{row.key}</td><td>{row.reference_c} °C</td><td>{row.sample if row.sample is not None else "—"} °{row.unit}</td><td>{expected}</td>{cells}</tr>')
    stress=score(truth,submit(drift(rows),inspect))["macro"]
    return Path(__file__).with_name('layout.html').read_text(encoding='utf8').replace('STRESS',f'{stress:.1%}').replace('CARD_LIST',''.join(cards)).replace('ROW_LIST',''.join(table)).replace('SUMMARY',f'{len(rows)} observations · seed {seed}')

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,default=28)
    parser.add_argument("--size",type=int,default=40)
    args=parser.parse_args()
    rows,truth=batch(args.seed,args.size)
    results=compare(rows,truth)
    for name,r in results.items():
        print(name,"accuracy",round(r["accuracy"],4),"macro F1",round(r["macro"],4))
    Path("index.html").write_text(report(rows,truth,results,args.seed),encoding="utf8")
