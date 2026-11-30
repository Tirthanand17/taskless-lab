"""Finite, hash-anchored review queue. Never repurpose a reserved topic for another date.

Future researched selections need a registered adapter and committed anchor. An empty
or exhausted queue is a successful no-op, not permission to recycle media.
"""
import argparse,datetime as dt,json,re
from pathlib import Path
from production_review_rc6 import sha,exact,need
from scheduled_review_rc17 import save_atomic,now
from run_monotonic_rc17 import D,selected
from batch_recovery_rc17 import batch
from autopilot.branch1_ops_inventory_rc14 import norm,matching
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
POLICY=D/"RC27_REVIEW_QUEUE_POLICY.json"
# Only reviewed Python adapters; queue data cannot select arbitrary executables.
from run_monotonic_rc19 import selected as selected19
from batch_recovery_rc20 import batch as batch19
from run_monotonic_rc22 import selected as selected22
from batch_recovery_rc22 import batch as batch22
from run_monotonic_rc27 import selected as selected27
from batch_recovery_rc27 import batch as batch27
ADAPTERS={"rc17":(selected,batch),"rc19":(selected19,batch19),"rc22":(selected22,batch22),"rc27":(selected27,batch27)}
def day(s):
    need(type(s) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",s),"date")
    return dt.date.fromisoformat(s)
def plan(policy,clock,ledger):
    need(type(policy) is dict and set(policy)=={"schema","review_only","reserved","jobs"} and policy["schema"]=="FLOWMINUTE_RC18_REVIEW_QUEUE_V1" and policy["review_only"] is True,"policy")
    need(type(clock) is dt.date and type(ledger) is dict,"clock or ledger")
    reserved=policy["reserved"];jobs=policy["jobs"]
    need(type(reserved) is list and type(jobs) is list and len(jobs)<=31,"queue bounds")
    used=[];keys=set();dates=set()
    def topic(t):
        need(type(t) is dict and set(t)=={"id","title","aliases"} and type(t["id"]) is str and re.fullmatch("[a-z][a-z0-9_]{1,70}",t["id"]) and type(t["title"]) is str and 1<=len(t["title"])<=100 and type(t["aliases"]) is list and all(type(a) is str and norm(a) for a in t["aliases"]),"topic schema")
        need(t["id"] not in keys and not any(matching(t["title"],x["title"],t["aliases"]) or matching(x["title"],t["title"],x["aliases"]) or set(map(norm,t["aliases"]))&set(map(norm,x["aliases"])) for x in used),"duplicate or reserved topic")
        used.append(t);keys.add(t["id"])
    # Historical reservations can contain similar topics; they are only a deny-list.
    for t in reserved:
        need(type(t) is dict and set(t)=={"id","title","aliases"} and type(t["id"]) is str and type(t["title"]) is str and type(t["aliases"]) is list and all(type(a) is str for a in t["aliases"]),"reserved schema")
        need(t["id"] not in keys,"duplicate reservation ID");keys.add(t["id"]);used.append(t)
    candidates=[]
    for j in jobs:
        need(type(j) is dict and set(j)=={"day","adapter","anchor","anchor_sha256","topics"} and j["adapter"] in ADAPTERS,"job schema")
        date=day(j["day"]);need(j["day"] not in dates,"duplicate day");dates.add(j["day"])
        need(type(j["anchor"]) is str and re.fullmatch(r"RC[0-9]+_[A-Z0-9_]+\.json",j["anchor"]) and type(j["anchor_sha256"]) is str and re.fullmatch("[a-f0-9]{64}",j["anchor_sha256"]),"anchor")
        need(type(j["topics"]) is list and len(j["topics"])==3,"three topics")
        for t in j["topics"]:topic(t)
        state=ledger.get(j["day"])
        if state is not None:
            need(type(state) is dict and state.get("anchor_sha256")==j["anchor_sha256"] and state.get("status") in ("RUNNING","COMPLETE","FAILED"),"ledger changed")
            continue
        if date>=clock:candidates.append((date,j))
    need(set(ledger)<=dates,"unexpected ledger entries")
    if not candidates:return None
    return min(candidates,key=lambda x:x[0])[1]
def tick(queue,assets,ffmpeg,clock=None):
    queue=queue.absolute();need(queue.is_dir() and not queue.is_symlink(),"queue folder")
    lock=queue/"queue.lock";lock.mkdir()
    status={}
    try:
        p=json.loads(POLICY.read_text("utf8"));lp=queue/"QUEUE_LEDGER.json";ledger=json.loads(lp.read_text("utf8")) if lp.exists() else {}
        clock=clock or dt.datetime.now(IST).date();j=plan(p,clock,ledger)
        status={"schema":"FLOWMINUTE_RC18_QUEUE_STATUS_V1","checked_at_utc":now(),"clock_ist":str(clock),"policy_sha256":sha(POLICY),"review_only":True,"youtube_uploads":0,"youtube_schedules":0}
        sp=queue/"QUEUE_STATUS.json"
        if j is None:
            status.update(status="NO_FRESH_REGISTERED_SELECTION",queued_jobs=len(p["jobs"]));save_atomic(sp,status);return status
        date=j["day"];anchor=D/j["anchor"];exact(anchor,j["anchor_sha256"])
        home=queue/date;source=home/"selection"
        sel,produce=ADAPTERS[j["adapter"]];r,rows=sel(source,anchor)
        need(r["day"]==date and [(t["id"],t["title"]) for t in j["topics"]]==[(t["topic"],t["title"]) for t in rows],"selection mismatch")
        for t in j["topics"]:
            actual=json.loads((source/t["id"]/"topic.json").read_text("utf8"));need(t["aliases"]==actual["aliases"],"alias mismatch")
        for f in ("production","recovery","review"):need(not (home/f).exists(),"existing output; manual review")
        ledger[date]={"anchor_sha256":j["anchor_sha256"],"status":"RUNNING"};save_atomic(lp,ledger)
        status.update(status="RUNNING",day=date);save_atomic(sp,status)
        try:
            produce(source,anchor,home/"production",home/"recovery",home/"review",assets,ffmpeg,False)
            report=home/"review"/({"rc19":"RC19_REVIEW_QA.json","rc22":"RC22_REVIEW_QA.json","rc27":"RC27_REVIEW_QA.json","rc17":"RC17_REVIEW_QA.json"}[j["adapter"]]);a=json.loads(report.read_text("utf8"))
            need(a["day"]==date and a["complete_daily_batch"] is True and a["release_ready_count"]==0 and a["youtube_uploads"]==a["youtube_schedules"]==0,"batch scope")
            ledger[date].update(status="COMPLETE",batch_sha256=sha(report))
            status.update(status="COMPLETE",day=date,batch_sha256=sha(report))
        except Exception as e:
            ledger[date].update(status="FAILED",error_type=type(e).__name__);status.update(status="FAILED",day=date,error_type=type(e).__name__);raise
        finally:
            save_atomic(lp,ledger);save_atomic(sp,status)
        return status
    except Exception as e:
        if not (queue/"QUEUE_STATUS.json").exists() or status.get("status") not in ("FAILED","COMPLETE"):
            save_atomic(queue/"QUEUE_STATUS.json",{"schema":"FLOWMINUTE_RC18_QUEUE_STATUS_V1","status":"FAILED_PREFLIGHT","checked_at_utc":now(),"error_type":type(e).__name__,"review_only":True,"youtube_uploads":0,"youtube_schedules":0})
        raise
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",required=True,type=Path);p.add_argument("--assets",required=True,type=Path);p.add_argument("--ffmpeg",required=True);a=p.parse_args();print(tick(a.queue,a.assets,a.ffmpeg))
