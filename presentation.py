"""Build standalone browser artifact from the measured audit log."""
from pathlib import Path
from html import escape
import json
from league import run

HERE=Path(__file__).resolve().parent
NAMES={"majority":"Always clean","range":"Range check","single":"One reference","median":"Median of three",
       "clone":"Exact copy","near":"One changed answer","skip":"Drops one row"}
def present(data):
    baseline=run(data['seeds'],('majority','range','single','median'))
    without=baseline['shares']['median']
    with_copies=sum(data['shares'][i] for i in ('median','clone','near'))
    if abs(without-with_copies)>1e-10:
        raise ValueError('Measured copy result changed. Recheck narrative.')
    rows=[]
    for name in NAMES:
        m=data['metrics'][name]
        score_cells=''.join(f'<td><meter value="{v}" max="1"></meter>{v:.2%}</td>'
                            for v in (m['scenarios'][s] for s in ('calibrated','one drift','two drift'))) if m['accepted'] else '<td colspan="3">Rejected · incomplete batch</td>'
        rows.append(f'<tr><th>{escape(NAMES[name])}</th>{score_cells}<td>{m["accepted"]}/{m["rounds"]}</td>'
                    f'<td>{m["utility"]:.2%}</td><td>{data["shares"][name]:.2%}</td></tr>')
    m=data['metrics']['median']['scenarios']
    details=[]
    for e in data['audit']:
        details.append(f'<tr data-peer="{e["peer"]}" data-seed="{e["seed"]}"><th>{NAMES[e["peer"]]}</th><td>{e["seed"]}</td><td>{e["scenario"]}</td><td>{e["macro"]:.2%}</td><td>{escape(e.get("error","Accepted"))}</td></tr>')
    opts=''.join(f'<option value="{n}">{title}</option>' for n,title in NAMES.items())
    seeds=''.join(f'<option>{s}</option>' for s in data['seeds'])
    return (HERE/'league-layout.html').read_text(encoding='utf8').replace('LEAGUE_ROWS',''.join(rows)).replace(
        'LOG_ROWS',''.join(details)).replace('PEER_OPTS',opts).replace('SEED_OPTS',seeds).replace(
        'BEFORE_COPY',f'{without:.2%}').replace('WITH_COPY',f'{with_copies:.2%}').replace(
        'ONE_DRIFT',f'{m["one drift"]:.2%}').replace('TWO_DRIFT',f'{m["two drift"]:.2%}')

if __name__=='__main__':
    result=json.loads((HERE/'evidence.json').read_text())
    (HERE/'league.html').write_text(present(result),encoding='utf8')
