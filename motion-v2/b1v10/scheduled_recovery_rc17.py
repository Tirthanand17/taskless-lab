"""Review-only recovery-aware scheduler entry point. No publishing capability."""
import argparse,json
from pathlib import Path
from production_review_rc6 import sha,exact,need
from scheduled_review_rc17 import save_atomic,now
from batch_recovery_rc17 import batch
from run_monotonic_rc17 import D,selected
def run(cfg):
    c=json.loads(cfg.read_text("utf8"))
    need(set(c)=={"source","workspace","anchor_sha256","assets","ffmpeg","recovery","out","review_only","adopt_only"} and c["review_only"] is True and type(c["adopt_only"]) is bool,"review-only config")
    source,work,assets,ff,recovery,out=map(Path,(c["source"],c["workspace"],c["assets"],c["ffmpeg"],c["recovery"],c["out"]))
    need(all(x.is_absolute() for x in (source,work,assets,ff,recovery,out)),"absolute paths")
    anchor=D/"RC17_SELECTION_QA.json";exact(anchor,c["anchor_sha256"]);r,_=selected(source,anchor)
    status=cfg.parent/"RECOVERY_TASK_STATUS.json";lock=cfg.parent/"recovery-task.lock";lock.mkdir()
    st={"version":"1.0.0-rc17","day":r["day"],"config_sha256":sha(cfg),"launcher_sha256":sha(Path(__file__)),"batch_source_sha256":sha(D/"batch_recovery_rc17.py"),"started_at_utc":now(),"status":"RUNNING","review_only":True,"adopt_only":c["adopt_only"],"youtube_uploads":0,"youtube_schedules":0}
    try:
        save_atomic(status,st)
        try:
            batch(source,anchor,work,recovery,out,assets,str(ff),c["adopt_only"])
            report=out/"RC17_REVIEW_QA.json";a=json.loads(report.read_text("utf8"))
            need(a["complete_daily_batch"] is True and a["release_ready_count"]==0 and a["youtube_uploads"]==a["youtube_schedules"]==0,"batch scope")
            st.update(status="COMPLETE",batch_sha256=sha(report))
        except Exception as e:
            st.update(status="FAILED",error_type=type(e).__name__)
            raise
        finally:
            st["finished_at_utc"]=now();save_atomic(status,st)
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--config",required=True,type=Path);a=p.parse_args();run(a.config)
