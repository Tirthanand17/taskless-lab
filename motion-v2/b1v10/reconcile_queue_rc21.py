"""Explicit, hash-anchored reconciliation of a failed review-only queue job."""
import argparse,copy,json
from pathlib import Path
from production_review_rc6 import sha,exact,need
from scheduled_review_rc17 import save_atomic,now
from review_queue_rc20 import D,POLICY,plan,day
from run_monotonic_rc19 import selected

def load(p):
    return json.loads(p.read_text("utf8"))

def plain(p):
    need(p.is_file() and not p.is_symlink(),"missing or linked evidence")
    return p

def update_status(queue,date,batch_hash):
    sp=queue/"QUEUE_STATUS.json"
    if sp.exists():
        st=load(plain(sp))
        if st.get("day")==date and st.get("status")=="FAILED":
            st.update(status="COMPLETE",batch_sha256=batch_hash,recovered=True,checked_at_utc=now())
            st.pop("error_type",None);save_atomic(sp,st)

def reconcile(queue,date,anchor,receipt,report_dir,clock):
    queue=queue.absolute()
    need(queue.is_dir() and not queue.is_symlink(),"queue folder")
    day(date)
    lock=queue/"queue.lock";lock.mkdir()
    try:
        policy=load(POLICY);lp=plain(queue/"QUEUE_LEDGER.json");ledger=load(lp)
        plan(policy,clock,ledger)
        jobs=[j for j in policy["jobs"] if j["day"]==date]
        need(len(jobs)==1 and jobs[0]["adapter"]=="rc19","registered job")
        j=jobs[0];need(anchor==D/j["anchor"],"registered anchor path");exact(anchor,j["anchor_sha256"])
        need(receipt.parent==D and receipt.name=="RC20_DEC04_BATCH_QA.json","trusted recovery receipt")
        need(report_dir==queue/date/"review-rc20" and not report_dir.is_symlink(),"registered recovery location")
        r=load(plain(receipt));local=plain(report_dir/"RC19_REVIEW_QA.json");exact(local,sha(receipt))
        need(r["version"]=="1.0.0-rc20" and r["day"]==date and r["selection_sha256"]==sha(anchor) and r["complete_daily_batch"] is True and r["adopt_only"] is True and r["failures"]==[] and r["release_ready_count"]==r["youtube_uploads"]==r["youtube_schedules"]==0 and r["live_inventory_complete"] is False,"recovery scope")
        exact(D/"batch_recovery_rc20.py",r["source_sha256"])
        _,rows=selected(queue/date/"selection",anchor)
        need(len(r["items"])==len(rows)==3,"batch size")
        for item,row in zip(r["items"],rows):
            k=row["topic"];folder=report_dir/k
            need(not folder.is_symlink() and item["topic"]==k and item["slot"]==row["slot"] and item["format"]==row["format"] and item["title"]==row["title"] and item["release_authorized"] is False and item["video_relative_path"]==k+"/video.mp4","item scope")
            exact(plain(folder/"video.mp4"),item["video_sha256"]);exact(plain(folder/"captions.srt"),item["captions_sha256"])
        for key in ("video_sha256","capture_sha256","narration_sha256"):
            need(len({i[key] for i in r["items"]})==3,"duplicate media")
        state=ledger.get(date,{})
        prior=plain(queue/date/"review"/"RC19_REVIEW_QA.json");failed=load(prior)
        need(failed["day"]==date and failed["selection_sha256"]==sha(anchor) and failed["complete_daily_batch"] is False and failed["failures"] and failed["release_ready_count"]==0,"original failure evidence")
        for item in failed["items"]:
            new=next(i for i in r["items"] if i["topic"]==item["topic"])
            need(all(item[k]==new[k] for k in ("video_sha256","captions_sha256","narration_sha256","capture_sha256")),"accepted item changed")
        journal=queue/date/"RC21_RECONCILIATION.json"
        expected={"anchor_sha256":sha(anchor),"status":"COMPLETE","batch_sha256":sha(local),"recovered":True,"original_failure_sha256":sha(prior)}
        if state==expected:
            z=load(plain(journal));need(z["after"]==expected and z["before"]["status"]=="FAILED","reconciliation evidence")
            update_status(queue,date,sha(local))
            return z
        need(state.get("status")=="FAILED" and state.get("anchor_sha256")==sha(anchor),"only failed job may be reconciled")
        z={"schema":"FLOWMINUTE_RC21_RECONCILIATION_V1","day":date,"before":state,"after":expected,"old_ledger_sha256":sha(lp),"review_only":True,"release_authorized":False,"youtube_uploads":0,"youtube_schedules":0}
        if journal.exists():
            need(load(plain(journal))==z,"existing reconciliation differs")
        else:
            with journal.open("x",encoding="utf8") as f:json.dump(z,f,indent=2);f.write("\n")
        ledger[date]=expected;save_atomic(lp,ledger)
        update_status(queue,date,sha(local))
        return z
    finally:lock.rmdir()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",required=True,type=Path);a=p.parse_args()
    q=a.queue.absolute();date="2026-12-04"
    import datetime as dt
    from review_queue_rc20 import IST
    print(reconcile(q,date,D/"RC19_SELECTION_20261204.json",D/"RC20_DEC04_BATCH_QA.json",q/date/"review-rc20",dt.datetime.now(IST).date()))
