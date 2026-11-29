"""Multi-day vetted experiment registry. New dates never reuse existing topics."""
import argparse,sqlite3
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from select_topics_rc12 import D,load
from daily_topics_rc9 import ROOT,inventory,duplicate
from production_review_rc6 import sha,need
from run_daily_rc10 import save,spec
from autopilot.daily_cloud_plan import PUBLISH_SLOTS,parse_day_ist
BANK="RC22_RESEARCH_BANK.json"
ROLES=("hook","demonstration","cause","fix","payoff","takeaway")
def steps(t):
    op=t["op"];x=t["input"]
    def r(c,v):return {"command":c,"result":v}
    if op=="strip_suffix":
        need(x=="report.txt","fixture");a=x.rstrip(".txt");b=x.removesuffix(".txt")
        need(a=="repor" and b=="report","suffix result")
        return [r("x.rstrip('.txt')",a),r("x",x),r("sorted(set('.txt'))",sorted(set(".txt"))),r("x.removesuffix('.txt')",b),r("rstrip / removesuffix",[a,b]),r("x.endswith('.txt')",x.endswith(".txt"))]
    if op=="groupby_runs":
        from itertools import groupby
        need(x==["A","B","A"],"fixture")
        g=lambda seq:[(k,len(list(v))) for k,v in groupby(seq)]
        a=[list(v) for v in g(x)];b=[list(v) for v in g(sorted(x))]
        need(len(a)==3 and len(b)==2,"group result")
        return [r("groups(x)",a),r("x",x),r("group keys",[k for k,n in a]),r("sorted(x)",sorted(x)),r("groups(sorted(x))",b),r("group counts",[len(a),len(b)])]
    if op=="rank_ties":
        need(x==[100,100,80],"fixture");db=sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE s(score INTEGER)")
            db.executemany("INSERT INTO s VALUES(?)",[(v,) for v in x])
            q=lambda s:[v[0] for v in db.execute(s)]
            a=q("SELECT rank() OVER(ORDER BY score DESC) FROM s ORDER BY score DESC")
            b=q("SELECT dense_rank() OVER(ORDER BY score DESC) FROM s ORDER BY score DESC")
            need(a==[1,1,3] and b==[1,1,2],"rank result")
            return [r("rank() OVER(ORDER BY score DESC)",a),r("SELECT score FROM s ORDER BY score DESC",q("SELECT score FROM s ORDER BY score DESC")),r("rank positions",a),r("dense_rank() OVER(ORDER BY score DESC)",b),r("rank / dense rank",[a,b]),r("SELECT count(*) FROM s",q("SELECT count(*) FROM s")[0])]
        finally:db.close()
    raise ValueError("unknown RC22 topic")
def topic(t,slot):
    return {**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
def prepare(local,out,day):
    parse_day_ist(day);alltopics=load(D/BANK);bank=[t for t in alltopics if t["day"]==day]
    rows,errors=inventory(ROOT,local);need(rows and not errors,"historical inventory incomplete")
    for name in ("RC12_CANDIDATES.json","RC14_RESEARCH_BANK.json","RC17_RESEARCH_BANK.json","RC19_RESEARCH_BANK.json"):
        rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in load(D/name)]
    rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in alltopics if t["day"]<day]
    need(len(bank)==3 and len({t["id"] for t in alltopics})==len(alltopics),"bank")
    out.mkdir(parents=True,exist_ok=False);selected=[]
    for t,slot in zip(bank,PUBLISH_SLOTS):
        need(t["format"]==slot[1] and duplicate(t,rows)==0,"historical duplicate or format mismatch")
        d=out/t["id"];d.mkdir();a=topic(t,slot);v=steps(a)
        save(d/"topic.json",a);save(d/"experiment.json",v);save(d/"narration_spec.json",spec(a))
        selected.append({"topic":t["id"],"title":t["title"],"format":t["format"],"slot":slot[0],"source_url":t["source_url"],"topic_sha256":sha(d/"topic.json"),"spec_sha256":sha(d/"narration_spec.json"),"experiment_sha256":sha(d/"experiment.json"),"experiment":v})
    r={"version":"1.0.0-rc22","day":day,"history_rows":len(rows),"historical_duplicates":0,"source_sha256":sha(Path(__file__)),"bank_sha256":sha(D/BANK),"selected":selected,"live_inventory_complete":False,"release_authorized":False}
    save(out/"REPLENISHMENT_QA.json",r);print("Verified selection",day,len(rows),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--local",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--day",required=True);a=p.parse_args();prepare(a.local,a.out,a.day)
