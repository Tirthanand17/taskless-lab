"""RC17 finite researched topic intake with actual fixture execution."""
import argparse,sqlite3,copy
from pathlib import Path
from select_topics_rc12 import D,load
from daily_topics_rc9 import ROOT,inventory,duplicate
from production_review_rc6 import sha,need
from run_daily_rc10 import save,spec
from autopilot.daily_cloud_plan import PUBLISH_SLOTS,parse_day_ist
BANK="RC17_RESEARCH_BANK.json"
ROLES=("hook","demonstration","cause","fix","payoff","takeaway")
def steps(t):
    op=t["op"];x=t["input"]
    def r(c,v):return {"command":c,"result":v}
    if op=="all_empty":
        need(x==[],"fixture")
        good=[True];bad=[False];check=lambda a:bool(a) and all(a)
        return [r("all([])",all(x)),r("len([])",len(x)),r("any(not v for v in [])",any(not v for v in x)),r("bool([]) and all([])",check(x)),r("check([]), check([True])",[check(x),check(good)]),r("check([False])",check(bad))]
    if op=="list_shared_rows":
        need(x==[0],"fixture")
        a=[[0]]*2;before=copy.deepcopy(a);a[0][0]=9
        b=[[0] for _ in range(2)];same=a[0] is a[1];b[0][0]=9
        return [r("a=[[0]]*2; a[0][0]=9",a),r("before",before),r("a[0] is a[1]",same),r("b=[[0] for _ in range(2)]",[[0],[0]]),r("b[0][0]=9",b),r("b[0] is b[1]",b[0] is b[1])]
    if op=="left_join_filter":
        need(x==["A","B"],"fixture")
        db=sqlite3.connect(":memory:")
        try:
            db.executescript("CREATE TABLE c(id TEXT); INSERT INTO c VALUES('A'),('B'); CREATE TABLE o(id TEXT, ok INT); INSERT INTO o VALUES('A',1);")
            q=lambda s:[a[0] for a in db.execute(s)]
            base="SELECT c.id FROM c LEFT JOIN o ON c.id=o.id"
            wrong=base+" WHERE o.ok=1 ORDER BY c.id";fixed=base+" AND o.ok=1 ORDER BY c.id"
            a,b=q(wrong),q(fixed);need(a==["A"] and b==["A","B"],"join result")
            return [r(wrong,a),r("SELECT id FROM c ORDER BY id",q("SELECT id FROM c ORDER BY id")),r("SELECT id FROM o WHERE ok=1",q("SELECT id FROM o WHERE ok=1")),r(fixed,b),r("WHERE / ON rows",[a,b]),r("B in ON result","B" in b)]
        finally:db.close()
    raise ValueError("unknown topic")
def topic(t,slot):
    return {**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
def prepare(local,out,day):
    parse_day_ist(day);bank=load(D/BANK);rows,errors=inventory(ROOT,local);need(rows and not errors,"historical inventory incomplete")
    for name in ("RC12_CANDIDATES.json","RC14_RESEARCH_BANK.json"):
        rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in load(D/name)]
    need(len(bank)==3 and len({t["id"] for t in bank})==3,"bank")
    out.mkdir(parents=True,exist_ok=False);selected=[]
    for t,slot in zip(bank,PUBLISH_SLOTS):
        need(t["format"]==slot[1] and duplicate(t,rows)==0,"historical duplicate or format mismatch")
        d=out/t["id"];d.mkdir();a=topic(t,slot);v=steps(a)
        save(d/"topic.json",a);save(d/"experiment.json",v);save(d/"narration_spec.json",spec(a))
        selected.append({"topic":t["id"],"title":t["title"],"format":t["format"],"slot":slot[0],"source_url":t["source_url"],"topic_sha256":sha(d/"topic.json"),"spec_sha256":sha(d/"narration_spec.json"),"experiment_sha256":sha(d/"experiment.json"),"experiment":v})
    r={"version":"1.0.0-rc17","day":day,"history_rows":len(rows),"historical_duplicates":0,"source_sha256":sha(Path(__file__)),"bank_sha256":sha(D/BANK),"selected":selected,"live_inventory_complete":False,"release_authorized":False}
    save(out/"REPLENISHMENT_QA.json",r);print(r,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--local",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--day",required=True);a=p.parse_args();prepare(a.local,a.out,a.day)
