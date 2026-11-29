"""Read-only queue readiness; no automatic publication or speculative replenishment."""
import argparse,datetime as dt,json
from pathlib import Path
from review_queue_rc20 import POLICY,D,IST,plan,day
from production_review_rc6 import exact,need,sha
from run_monotonic_rc19 import selected

def health(queue,clock):
    need(queue.is_dir() and not queue.is_symlink(),"queue folder")
    need(not (queue/"queue.lock").exists(),"queue busy")
    policy=json.loads(POLICY.read_text("utf8"))
    lp=queue/"QUEUE_LEDGER.json";ledger=json.loads(lp.read_text("utf8")) if lp.exists() else {}
    nxt=plan(policy,clock,ledger);fresh=[];held=[];completed=[];expired=[]
    for j in policy["jobs"]:
        date=j["day"];state=ledger.get(date)
        if state:
            (completed if state["status"]=="COMPLETE" else held).append(date)
        elif day(date)<clock:expired.append(date)
        else:
            anchor=D/j["anchor"];exact(anchor,j["anchor_sha256"])
            need(j["adapter"]=="rc19","unvalidated health adapter")
            _,rows=selected(queue/date/"selection",anchor)
            need([(r["topic"],r["title"]) for r in rows]==[(t["id"],t["title"]) for t in j["topics"]],"selection mismatch")
            fresh.append(date)
    need(not (queue/"queue.lock").exists(),"queue became busy")
    return {"schema":"FLOWMINUTE_RC21_QUEUE_HEALTH_V1","as_of_ist":str(clock),"policy_sha256":sha(POLICY),"completed":completed,"held":held,"expired":expired,"fresh_registered":fresh,"next_day":nxt["day"] if nxt else None,"replenishment_required":len(fresh)<2,"fresh_topic_count":3*len(fresh),"review_only":True,"release_authorized":False}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",type=Path,required=True);a=p.parse_args()
    print(json.dumps(health(a.queue,dt.datetime.now(IST).date()),indent=2))
