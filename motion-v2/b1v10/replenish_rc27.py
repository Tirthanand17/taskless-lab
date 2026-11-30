"""Multi-day vetted experiment registry. New dates never reuse existing topics."""
import argparse,sqlite3
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from select_topics_rc12 import D,load
from daily_topics_rc9 import ROOT,inventory,duplicate
from production_review_rc6 import sha,need
from run_daily_rc10 import save,spec
from autopilot.daily_cloud_plan import PUBLISH_SLOTS,parse_day_ist
BANK="RC27_RESEARCH_BANK.json"
ROLES=("hook","demonstration","cause","fix","payoff","takeaway")
def steps(t):
    op=t["op"];x=t["input"]
    def r(c,v):return {"command":c,"result":v}
    if op=="sort_returns_none":
        need(x==[3,1,2],"fixture")
        y=x.copy();a=y.sort();b=sorted(x)
        need(a is None and y==b==[1,2,3] and x==[3,1,2],"sort result")
        return [r("y.sort()",a),r("x",x),r("y after sort",y),r("sorted(x)",b),r("return values",[a,b]),r("original x",x)]
    if op=="text_false_truth":
        need(x=="False","fixture");a=bool(x);b=x.lower()=="true"
        need(a is True and b is False,"truth result")
        return [r("bool(x)",a),r("repr(x)",repr(x)),r("len(x)",len(x)),r("x.lower() == 'true'",b),r("bool / comparison",[a,b]),r("x.lower() in ('true','false')",x.lower() in ("true","false"))]
    if op=="sqlite_int_division":
        need(x==[3,2],"fixture");db=sqlite3.connect(":memory:")
        try:
            q=lambda s:db.execute(s).fetchone()[0]
            a=q("SELECT 3/2");b=q("SELECT CAST(3 AS REAL)/2")
            need(a==1 and type(a) is int and b==1.5 and type(b) is float,"division result")
            return [r("SELECT 3/2",a),r("SELECT 3, 2",x),r("SELECT typeof(3/2)",q("SELECT typeof(3/2)")),r("SELECT CAST(3 AS REAL)/2",b),r("integer / real",[a,b]),r("SELECT typeof(CAST(3 AS REAL)/2)",q("SELECT typeof(CAST(3 AS REAL)/2)"))]
        finally:db.close()
    raise ValueError("unknown RC27 topic")
def topic(t,slot):
    return {**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
def prepare(local,out,day):
    parse_day_ist(day);alltopics=load(D/BANK);bank=[t for t in alltopics if t["day"]==day]
    rows,errors=inventory(ROOT,local);need(rows and not errors,"historical inventory incomplete")
    for name in ("RC12_CANDIDATES.json","RC14_RESEARCH_BANK.json","RC17_RESEARCH_BANK.json","RC19_RESEARCH_BANK.json","RC22_RESEARCH_BANK.json"):
        rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in load(D/name)]
    rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in alltopics if t["day"]<day]
    need(len(bank)==3 and len({t["id"] for t in alltopics})==len(alltopics),"bank")
    out.mkdir(parents=True,exist_ok=False);selected=[]
    for t,slot in zip(bank,PUBLISH_SLOTS):
        need(t["format"]==slot[1] and duplicate(t,rows)==0,"historical duplicate or format mismatch")
        d=out/t["id"];d.mkdir();a=topic(t,slot);v=steps(a)
        save(d/"topic.json",a);save(d/"experiment.json",v);save(d/"narration_spec.json",spec(a))
        selected.append({"topic":t["id"],"title":t["title"],"format":t["format"],"slot":slot[0],"source_url":t["source_url"],"topic_sha256":sha(d/"topic.json"),"spec_sha256":sha(d/"narration_spec.json"),"experiment_sha256":sha(d/"experiment.json"),"experiment":v})
    r={"version":"1.0.0-rc27","day":day,"history_rows":len(rows),"historical_duplicates":0,"source_sha256":sha(Path(__file__)),"bank_sha256":sha(D/BANK),"selected":selected,"live_inventory_complete":False,"release_authorized":False}
    save(out/"REPLENISHMENT_QA.json",r);print("Verified selection",day,len(rows),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--local",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--day",required=True);a=p.parse_args();prepare(a.local,a.out,a.day)
