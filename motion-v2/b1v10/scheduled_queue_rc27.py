"""Scheduled review queue with a persisted, fail-closed replenishment signal."""
import argparse,datetime as dt
from pathlib import Path
from review_queue_rc27 import tick,IST
from queue_health_rc27 import health
from production_review_rc6 import need
from scheduled_review_rc17 import save_atomic,now
def record_health(q):
    need(q.is_dir() and not q.is_symlink() and not (q/"queue.lock").exists(),"queue busy or unavailable")
    path=q/"RC27_QUEUE_HEALTH.json"
    need(not path.is_symlink() and not path.with_suffix(".tmp").is_symlink(),"unsafe health path")
    result=health(q,dt.datetime.now(IST).date())
    save_atomic(path,result);return result
def run(q,assets,ffmpeg,health_only=False):
    if health_only:return record_health(q)
    # A failed tick must stay failed; a health report must not mask that result.
    try:return tick(q,assets,ffmpeg)
    finally:
        if not (q/"queue.lock").exists():
            try:record_health(q)
            except Exception:print("QUEUE HEALTH UNVERIFIED",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",required=True,type=Path);p.add_argument("--assets",required=True,type=Path);p.add_argument("--ffmpeg",required=True);p.add_argument("--health-only",action="store_true");a=p.parse_args()
    print(run(a.queue,a.assets,a.ffmpeg,a.health_only))
