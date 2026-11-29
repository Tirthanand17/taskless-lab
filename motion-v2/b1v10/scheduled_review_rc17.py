"""Review-only scheduled launch: fixed trusted anchor, one workspace, local logs.
No network or YouTube mutations. Task Scheduler invokes this in the existing account.
"""
import argparse,datetime,json,os,subprocess,sys
from pathlib import Path
from production_review_rc6 import sha,exact,need
from run_monotonic_rc17 import selected,D
def save_atomic(path,obj):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf8")
    os.replace(tmp,path)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def run(cfg):
    c=json.loads(cfg.read_text("utf8"))
    need(set(c)=={"source","workspace","anchor_sha256","assets","ffmpeg","review_only"} and c["review_only"] is True,"review-only config")
    source,work,assets,ff=map(Path,(c["source"],c["workspace"],c["assets"],c["ffmpeg"]))
    need(all(x.is_absolute() for x in (source,work,assets,ff)),"absolute local paths")
    anchor=D/"RC17_SELECTION_QA.json";exact(anchor,c["anchor_sha256"]);r,_=selected(source,anchor)
    status=cfg.parent/"TASK_STATUS.json";log=cfg.parent/"task.log";lock=cfg.parent/"task.lock";lock.mkdir()
    st={"version":"1.0.0-rc17","day":r["day"],"config_sha256":sha(cfg),"runner_sha256":sha(D/"run_monotonic_rc17.py"),"launcher_sha256":sha(Path(__file__)),"started_at_utc":now(),"status":"RUNNING","review_only":True,"youtube_uploads":0,"youtube_schedules":0}
    try:
        save_atomic(status,st)
        with log.open("a",encoding="utf8") as f:
            f.write("\nSTART "+st["started_at_utc"]+"\n");f.flush()
            try:
                subprocess.run([sys.executable,str(D/"run_monotonic_rc17.py"),"--source",str(source),"--workspace",str(work),"--anchor",str(anchor),"--assets",str(assets),"--ffmpeg",str(ff)],cwd=D,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=2400)
                report=work/"RC17_BATCH_QA.json";a=json.loads(report.read_text("utf8"))
                need(a["day"]==r["day"] and a["selection_sha256"]==sha(anchor) and len(a["slots"])==3 and a["release_ready_count"]==0 and a["youtube_uploads"]==a["youtube_schedules"]==0,"batch scope")
                st.update(status="COMPLETE",batch_sha256=sha(report))
            except Exception as e:
                st.update(status="FAILED",error_type=type(e).__name__)
                raise
            finally:
                st["finished_at_utc"]=now();save_atomic(status,st)
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--config",required=True,type=Path);a=p.parse_args();run(a.config)
