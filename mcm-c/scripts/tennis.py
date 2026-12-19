"""One-step, pre-point forecasting demonstration. Python 3.10+."""
import csv, hashlib, json, random, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

def run(path):
    games = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            s, y = int(r["server"]), int(r["point_victor"])
            if s not in (1,2) or y not in (1,2):
                raise ValueError("Unexpected server or victor")
            games[r["match_id"]].append((int(r["point_no"]), s, int(y==1)))
    for k,v in games.items():
        v.sort()
        if [x[0] for x in v] != list(range(1,len(v)+1)):
            raise ValueError("Point sequence: "+k)
    keys = sorted(games)
    if len(keys)<12:
        raise ValueError("Need at least 12 matches")
    a,b = int(.6*len(keys)),int(.8*len(keys))
    train,val,test = keys[:a],keys[a:b],keys[b:]
    rate = mean(y if s==1 else 1-y for k in train for _,s,y in games[k])
    def loss(k,alpha):
        state,total = 0.,0.
        for _,s,y in games[k]:
            base = rate if s==1 else 1-rate
            pred = min(1,max(0,base+.2*state))
            total += (pred-y)**2
            state = (1-alpha)*state + alpha*(y-base)
        return total/len(games[k])
    validation = {p:mean(loss(k,p) for k in val) for p in [0,.05,.15,.35]}
    best = min(validation,key=validation.get)
    candidate = min([p for p in validation if p],key=validation.get)
    scores = {k:[loss(k,0),loss(k,candidate)] for k in test}
    delta = [v-u for u,v in scores.values()]
    rng = random.Random(2027)
    boot = sorted(mean(rng.choices(delta,k=len(delta))) for _ in range(5000))
    return dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),points=sum(map(len,games.values())),
                train=train,validation=val,test=test,server_win=rate,val_brier=validation,
                selected_alpha=best,challenger_alpha=candidate,test_by_match=scores,
                baseline=mean(x[0] for x in scores.values()),challenger=mean(x[1] for x in scores.values()),
                difference=mean(delta),bootstrap95=[boot[124],boot[4874]])

if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
