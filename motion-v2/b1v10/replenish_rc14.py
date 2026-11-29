"""RC14 replenishment: bounded verified experiments, not automatic render authorization."""
import argparse,sqlite3,json
from pathlib import Path
from select_topics_rc12 import D,load,steps as old_steps
from daily_topics_rc9 import ROOT,inventory,duplicate
from production_review_rc6 import sha,exact,need
from run_daily_rc10 import save,spec
from autopilot.daily_cloud_plan import PUBLISH_SLOTS
BANK="RC14_RESEARCH_BANK.json"
ROLES=("hook","demonstration","cause","fix","payoff","takeaway")
def steps(t):
    x=t["input"];op=t["op"]
    def r(cmd,v):return {"command":cmd,"result":v}
    if op=="zip_mismatch":
        need(x==[[1,2,3],["A","B"]],"zip fixture")
        a,b=x;normal=[list(v) for v in zip(a,b)]
        try:list(zip(a,b,strict=True));raise AssertionError("expected mismatch")
        except ValueError:strict="ValueError"
        fixed=[list(v) for v in zip(a,b+["C"],strict=True)]
        need(len(normal)==2 and strict=="ValueError" and len(fixed)==3,"zip result")
        return [r("list(zip(a,b))",normal),r("a,b",x),r("len(list(zip(a,b)))",len(normal)),r("list(zip(a,b,strict=True))",strict),r("list(zip(a,b+['C'],strict=True))",fixed),r("len(a)==len(b)",len(a)==len(b))]
    if op=="dict_none":
        need(x=={"present":None},"dict fixture")
        a=x.get("present");b=x.get("missing");p="present" in x;q="missing" in x
        need(a is None and b is None and p and not q,"dict result")
        return [r("d.get('present'), d.get('missing')",[a,b]),r("list(d)",list(x)),r("d.get('present') == d.get('missing')",a==b),r("'present' in d",p),r("membership comparison",[p,q]),r("d.get('present', 'default')",x.get("present","default"))]
    if op=="sum_empty":
        need(x==[10,20],"sum fixture")
        db=sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE t(v INTEGER)");db.executemany("INSERT INTO t VALUES(?)",[(v,) for v in x])
            q=lambda s:db.execute(s).fetchone()[0]
            normal=q("SELECT sum(v) FROM t");empty=q("SELECT sum(v) FROM t WHERE v<0");fixed=q("SELECT coalesce(sum(v),0) FROM t WHERE v<0");total=q("SELECT total(v) FROM t WHERE v<0")
            need(normal==30 and empty is None and type(fixed) is int and fixed==0 and type(total) is float and total==0.0,"sum result")
            return [r("SELECT sum(v) FROM t WHERE v<0",empty),r("SELECT sum(v) FROM t",normal),r("SELECT count(*) FROM t WHERE v<0",q("SELECT count(*) FROM t WHERE v<0")),r("SELECT coalesce(sum(v),0) FROM t WHERE v<0",fixed),r("SUM / COALESCE / TOTAL",[empty,fixed,total]),r("empty SUM is NULL",empty is None)]
        finally:db.close()
    return old_steps(t)
def prepare(local,out):
    bank=load(D/BANK);rows,errors=inventory(ROOT,local);need(rows and not errors,"historical inventory incomplete")
    old=load(D/"RC12_CANDIDATES.json")
    rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in old]
    need(len({t["id"] for t in bank})==3,"unique candidate ids")
    out.mkdir(parents=True,exist_ok=False);selected=[]
    for t,slot in zip(bank,PUBLISH_SLOTS):
        need(t["format"]==slot[1] and duplicate(t,rows)==0,"duplicate or slot mismatch")
        v=steps(t);need(len(v)==6,"experiment result count")
        row={**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
        d=out/t["id"];d.mkdir();save(d/"topic.json",row);save(d/"experiment.json",v);save(d/"narration_spec.json",spec(row))
        selected.append({"topic":t["id"],"title":t["title"],"format":t["format"],"slot":slot[0],"source_url":t["source_url"],"topic_sha256":sha(d/"topic.json"),"spec_sha256":sha(d/"narration_spec.json"),"experiment_sha256":sha(d/"experiment.json"),"experiment":v})
    r={"version":"1.0.0-rc14","day":"2026-12-02","history_rows":len(rows),"historical_duplicates":0,"source_sha256":sha(Path(__file__)),"bank_sha256":sha(D/BANK),"selected":selected,"live_inventory_complete":False,"capture_and_render_adapter_integrated":False,"release_authorized":False}
    save(out/"REPLENISHMENT_QA.json",r);print(json.dumps(r,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--local",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();prepare(a.local,a.out)
