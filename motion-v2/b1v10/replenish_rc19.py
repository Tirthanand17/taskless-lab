"""Multi-day vetted experiment registry. New dates never reuse existing topics."""
import argparse,sqlite3
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from select_topics_rc12 import D,load
from daily_topics_rc9 import ROOT,inventory,duplicate
from production_review_rc6 import sha,need
from run_daily_rc10 import save,spec
from autopilot.daily_cloud_plan import PUBLISH_SLOTS,parse_day_ist
BANK="RC19_RESEARCH_BANK.json"
ROLES=("hook","demonstration","cause","fix","payoff","takeaway")
def steps(t):
    op=t["op"];x=t["input"]
    def r(c,v):return {"command":c,"result":v}
    if op=="sort_numeric_text":
        need(x==["2","10","1"],"fixture")
        a=sorted(x);b=sorted(x,key=int)
        return [r("sorted(x)",a),r("x",x),r("'10' < '2'","10"<"2"),r("sorted(x,key=int)",b),r("text / numeric order",[a,b]),r("type(sorted(x,key=int)[0]).__name__",type(b[0]).__name__)]
    if op=="round_even":
        need(x==[2.5,3.5],"fixture")
        a=[round(v) for v in x];b=[int(Decimal(str(v)).quantize(Decimal("1"),rounding=ROUND_HALF_UP)) for v in x]
        return [r("[round(v) for v in x]",a),r("x",x),r("all(v%2==0 for v in rounded)",all(v%2==0 for v in a)),r("Decimal: ROUND_HALF_UP",b),r("even / half up",[a,b]),r("round(4.5)",round(4.5))]
    if op=="eager_default":
        need(x==["A"],"fixture")
        d={"A":7};calls=[]
        def build():calls.append("called");return 9
        a=d.setdefault("A",build());n=len(calls);calls.clear()
        if "A" not in d:d["A"]=build()
        return [r("d.setdefault('A',build()); len(calls)",n),r("list(d)",list(d)),r("returned value",a),r("if 'A' not in d: d['A']=build()",d["A"]),r("len(calls)",len(calls)),r("d['A']",d["A"])]
    if op=="chain_compare":
        need(x==[3,2,1],"fixture");a,b,c=x
        return [r("a<b<c, (a<b)<c",[a<b<c,(a<b)<c]),r("a,b,c",x),r("a<b, b<c",[a<b,b<c]),r("a<b and b<c",a<b and b<c),r("chain equals explicit check",(a<b<c)==(a<b and b<c)),r("(a<b)<c",(a<b)<c)]
    if op in ("not_in_null","having_groups"):
        need(x==["A","B"],"fixture");db=sqlite3.connect(":memory:")
        try:
            q=lambda s:[list(v) for v in db.execute(s)]
            if op=="not_in_null":
                db.executescript("CREATE TABLE c(id TEXT); INSERT INTO c VALUES('A'),('B'); CREATE TABLE e(id TEXT); INSERT INTO e VALUES('A'),(NULL);")
                wrong="SELECT id FROM c WHERE id NOT IN (SELECT id FROM e)"
                fixed="SELECT id FROM c WHERE NOT EXISTS (SELECT 1 FROM e WHERE e.id=c.id)"
                a,b=q(wrong),q(fixed);need(a==[] and b==[["B"]],"membership result")
                return [r(wrong,a),r("SELECT id FROM e",q("SELECT id FROM e")),r("SELECT 'B' NOT IN (SELECT id FROM e)",q("SELECT 'B' NOT IN (SELECT id FROM e)")[0][0]),r(fixed,b),r("NOT IN / NOT EXISTS",[a,b]),r("SELECT id FROM c",q("SELECT id FROM c"))]
            db.executescript("CREATE TABLE s(k TEXT,v INT); INSERT INTO s VALUES('A',6),('A',6),('B',5);")
            wrong="SELECT k,sum(v) FROM s WHERE v>10 GROUP BY k"
            fixed="SELECT k,sum(v) FROM s GROUP BY k HAVING sum(v)>10"
            a,b=q(wrong),q(fixed);need(a==[] and b==[["A",12]],"group result")
            return [r("SELECT k,sum(v) FROM s GROUP BY k",q("SELECT k,sum(v) FROM s GROUP BY k")),r("SELECT * FROM s",q("SELECT * FROM s")),r(wrong,a),r(fixed,b),r("WHERE / HAVING",[a,b]),r("SELECT count(*) FROM s",q("SELECT count(*) FROM s")[0][0])]
        finally:db.close()
    raise ValueError("unknown topic")
def topic(t,slot):
    return {**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
def prepare(local,out,day):
    parse_day_ist(day);alltopics=load(D/BANK);bank=[t for t in alltopics if t["day"]==day]
    rows,errors=inventory(ROOT,local);need(rows and not errors,"historical inventory incomplete")
    for name in ("RC12_CANDIDATES.json","RC14_RESEARCH_BANK.json","RC17_RESEARCH_BANK.json"):
        rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in load(D/name)]
    rows += [(t["id"],t["title"]+" "+" ".join(t["aliases"])) for t in alltopics if t["day"]<day]
    need(len(bank)==3 and len({t["id"] for t in alltopics})==len(alltopics),"bank")
    out.mkdir(parents=True,exist_ok=False);selected=[]
    for t,slot in zip(bank,PUBLISH_SLOTS):
        need(t["format"]==slot[1] and duplicate(t,rows)==0,"historical duplicate or format mismatch")
        d=out/t["id"];d.mkdir();a=topic(t,slot);v=steps(a)
        save(d/"topic.json",a);save(d/"experiment.json",v);save(d/"narration_spec.json",spec(a))
        selected.append({"topic":t["id"],"title":t["title"],"format":t["format"],"slot":slot[0],"source_url":t["source_url"],"topic_sha256":sha(d/"topic.json"),"spec_sha256":sha(d/"narration_spec.json"),"experiment_sha256":sha(d/"experiment.json"),"experiment":v})
    r={"version":"1.0.0-rc19","day":day,"history_rows":len(rows),"historical_duplicates":0,"source_sha256":sha(Path(__file__)),"bank_sha256":sha(D/BANK),"selected":selected,"live_inventory_complete":False,"release_authorized":False}
    save(out/"REPLENISHMENT_QA.json",r);print("Verified selection",day,len(rows),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--local",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--day",required=True);a=p.parse_args();prepare(a.local,a.out,a.day)
