"""Independent synthetic train/test generators; demonstration, not empirical fraud evidence."""
import json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix,precision_score,recall_score,average_precision_score
from .risk import Withdrawal,assess
from .demo import sample
def generate(seed,n):
    rng=np.random.default_rng(seed);x=[];y=[];rules=[];blocks=[]
    for i in range(n):
        fraud=bool(rng.random()<.035)
        # Latent scenario drives partially overlapping features; fraud status is
        # never computed from policy decisions. Shift intentionally lowers detection.
        shift=seed==303
        p=[.57,.43,.49,.19,.08] if fraud else [.12,.045,.09,.002,.035]
        if shift and fraud:p=[.43,.30,.38,.10,.06]
        new,change,device,flagged,missing=[bool(rng.random()<v) for v in p]
        unknown=not flagged and rng.random()<.05
        velocity=int(rng.poisson(2.8 if fraud else .9))
        cents=max(100,int(rng.lognormal(11.7 if fraud else 10.2,1.4)))
        w=Withdrawal.parse(sample(f"E-{seed}-{i}",new_destination=new,recent_security_change=change,new_device=device,
            risk_intel="flagged" if flagged else "unknown" if unknown else "clear",approval_verified=not missing,
            velocity_1h=velocity,value_usd_cents=cents))
        x.append([new,change,device,flagged,unknown,missing,velocity,np.log1p(cents)])
        y.append(int(fraud));r=assess(w)["decision"];rules.append(int(r!="eligible"));blocks.append(int(r=="blocked"))
    return np.array(x,dtype=float),np.array(y),np.array(rules),np.array(blocks)
def metrics(y,p):
    tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel()
    return {"n":len(y),"fraud":int(y.sum()),"tp":int(tp),"fp":int(fp),"fn":int(fn),"tn":int(tn),
        "recall":round(float(recall_score(y,p,zero_division=0)),4),"precision":round(float(precision_score(y,p,zero_division=0)),4),
        "false_positive_rate":round(float(fp/(fp+tn)),4)}
def run():
    x,y,_,_=generate(101,12000);cal,cy,_,_=generate(202,5000)
    model=LogisticRegression(class_weight="balanced",max_iter=500).fit(x,y)
    probs=model.predict_proba(cal)[:,1]
    # Choose threshold on calibration data only: maximize recall under 10% FPR.
    candidates=[]
    for t in np.linspace(.05,.99,95):
        m=metrics(cy,probs>=t)
        if m["false_positive_rate"]<=.10:candidates.append((m["recall"],m["precision"],float(t)))
    threshold=max(candidates)[2] if candidates else 1.0
    results={"scope":"Entirely synthetic; not loss prevention or real-world accuracy","train_seed":101,"calibration_seed":202,"threshold":round(threshold,4),"tests":{}}
    for seed in (301,303):
        tx,ty,policy,blocked=generate(seed,8000);p=model.predict_proba(tx)[:,1]
        results["tests"][str(seed)]={"scenario":"distribution shift" if seed==303 else "baseline","policy_hold_or_block":metrics(ty,policy),
            "policy_hard_block_only":metrics(ty,blocked),"logistic_research_candidate":metrics(ty,p>=threshold),
            "logistic_average_precision":round(float(average_precision_score(ty,p)),4)}
    return results
if __name__=="__main__":
    r=run();Path("docs/evaluation.json").write_text(json.dumps(r,indent=2)+"\n");print(json.dumps(r,indent=2))
