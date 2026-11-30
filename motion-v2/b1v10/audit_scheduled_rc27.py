"""Verify an actual fresh scheduled batch, never infer media success from launch."""
import argparse,json,datetime as dt,re
from pathlib import Path
from production_review_rc6 import exact,need,sha,inspect_video,inspect_audio
from review_queue_rc27 import D,POLICY,ADAPTERS
from scheduled_review_rc17 import now,save_atomic

def load(p):
    need(p.is_file() and not p.is_symlink(),"missing or linked evidence")
    return json.loads(p.read_text("utf8"))

def scope(report,date,anchor,items):
    need(report["day"]==date and report["selection_sha256"]==anchor and report["adopt_only"] is False and report["complete_daily_batch"] is True and report["failures"]==[] and report["release_ready_count"]==report["youtube_uploads"]==report["youtube_schedules"]==0,"not a fresh complete review batch")
    need(len(items)==3 and all(x["release_authorized"] is False for x in items),"review items")
    for k in ("video_sha256","capture_sha256","narration_sha256"):need(len({x[k] for x in items})==3,"duplicate media")
    need(report["verified_frames"]==sum(x["frames"] for x in items) and report["capture_frames"]==sum(x["capture_frames"] for x in items),"frame totals")

def trace_check(queue,status):
    need(not (queue/"rc27-launch.lock").exists(),"launcher still running")
    p=queue/"RC27_LAUNCH_STATUS.json";r=load(p)
    need(r["schema"]=="FLOWMINUTE_RC27_LAUNCH_V1" and r["status"]=="COMPLETE" and r["child_exit_code"]==0 and r["review_only"] is True and r["release_authorized"] is False,"launcher failed")
    start,end,queued=(dt.datetime.fromisoformat(x) for x in (r["started_at_utc"],r["finished_at_utc"],status["checked_at_utc"]))
    need(start.tzinfo is not None and end.tzinfo is not None and queued.tzinfo is not None and start<=queued<=end and 0<(end-start).total_seconds()<=2500,"launch time mismatch")
    need(type(r["log"]) is str and re.fullmatch(r"[0-9]{8}T[0-9]{12}Z[.]log",r["log"]),"log name")
    folder=queue/"rc27-launch-logs";log=folder/r["log"]
    need(folder.is_dir() and not folder.is_symlink() and log.is_file() and not log.is_symlink() and 0<log.stat().st_size<=20000000,"launch log missing")
    return {"launcher_trace_sha256":sha(p),"launcher_log_sha256":sha(log),"started_at_utc":r["started_at_utc"],"finished_at_utc":r["finished_at_utc"]}
def audit(queue,date,ffmpeg,task_result):
    need(type(task_result) is int and task_result==0,"scheduler did not exit successfully")
    need(queue.is_dir() and not queue.is_symlink(),"queue folder")
    lock=queue/"queue.lock";lock.mkdir()
    try:
        policy=load(POLICY);jobs=[j for j in policy["jobs"] if j["day"]==date]
        need(len(jobs)==1,"unregistered date");j=jobs[0];anchor=D/j["anchor"];exact(anchor,j["anchor_sha256"])
        state=load(queue/"QUEUE_LEDGER.json")[date]
        need(state["status"]=="COMPLETE" and state["anchor_sha256"]==sha(anchor) and not state.get("recovered"),"not fresh completed ledger")
        status=load(queue/"QUEUE_STATUS.json")
        need(status["day"]==date and status["status"]=="COMPLETE" and status["batch_sha256"]==state["batch_sha256"] and status["policy_sha256"]==sha(POLICY) and status["review_only"] is True,"queue status mismatch")
        trace=trace_check(queue,status)
        home=queue/date;review=home/"review";name={"rc19":"RC19_REVIEW_QA.json","rc22":"RC22_REVIEW_QA.json","rc27":"RC27_REVIEW_QA.json"}[j["adapter"]]
        rp=review/name;exact(rp,state["batch_sha256"]);r=load(rp);items=r["items"]
        scope(r,date,sha(anchor),items)
        exact(D/{"rc19":"batch_recovery_rc20.py","rc22":"batch_recovery_rc22.py","rc27":"batch_recovery_rc27.py"}[j["adapter"]],r["source_sha256"])
        _,rows=ADAPTERS[j["adapter"]][0](home/"selection",anchor)
        for x,row in zip(items,rows):
            k=row["topic"];need(x["topic"]==k and x["title"]==row["title"] and x["slot"]==row["slot"] and x["format"]==row["format"] and x["video_relative_path"]==k+"/video.mp4","candidate mismatch")
            f=review/k;need(not f.is_symlink(),"linked media")
            v=f/"video.mp4";exact(v,x["video_sha256"]);exact(f/"captions.srt",x["captions_sha256"])
            inspect_video(v,[1080,1920] if x["format"]=="short" else [1920,1080],30,x["frames"],ffmpeg,True)
            inspect_audio(v,ffmpeg,x["frames"]*1600)
        return {"schema":"FLOWMINUTE_RC27_FRESH_TASK_AUDIT_V1","day":date,"checked_at_utc":now(),"scheduler_result_supplied":task_result,**trace,"selection_sha256":sha(anchor),"batch_sha256":sha(rp),"verified_frames":r["verified_frames"],"capture_frames":r["capture_frames"],"verified_videos":3,"fresh_production":True,"review_only":True,"release_authorized":False,"youtube_uploads":0,"youtube_schedules":0}
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",type=Path,required=True);p.add_argument("--day",required=True);p.add_argument("--ffmpeg",required=True);p.add_argument("--task-result",type=int,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    need(not a.out.exists() and not a.out.is_symlink(),"output exists")
    r=audit(a.queue,a.day,a.ffmpeg,a.task_result);save_atomic(a.out,r);print(r)
