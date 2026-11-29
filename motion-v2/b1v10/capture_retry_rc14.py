"""Bounded local capture recovery only. Never retries upload or unknown failures."""
import argparse,json,subprocess,sys,tempfile,time,shutil
from pathlib import Path
from production_review_rc6 import sha,exact,need
from select_topics_rc12 import D,load,steps
TRANSIENT={"bad window","dedicated console minimized before capture","dedicated console minimized during capture","dedicated console not ready after allocation","console geometry did not stabilize","window grab repeatedly failed","window resized","capture timing drift during sampling","capture timing drift"}
def finalize(topic,narration,out,dst,i,logs,adopted=False):
    need(not out.exists(),"output exists")
    r=load(dst/"LIVE_CAPTURE_QA.json")
    exact(dst/"DAILY_LIVE_CAPTURE.mp4",r["capture_sha256"]);exact(topic,r["topic_sha256"]);exact(narration,r["narration_report_sha256"])
    need(r["continuous"] is True and r["release_authorized"] is False and r["max_sample_lag_seconds"]<.35 and r["transient_blank_frames"]==[] and not (dst/"window.rgb").exists() and not (dst/"FAILURE_QA.json").exists(),"capture quality")
    need([e["result"] for e in r["events"]]==[x["result"] for x in steps(load(topic))],"fixture result")
    need(set(r["source_sha256"])=={"capture_gdi_rc13p4.py","window_bitmap_rc13.py","live_generic_rc12.py","select_topics_rc12.py"},"source set")
    for name,h in r["source_sha256"].items():exact(D/name,h);exact(dst/name,h)
    shutil.copytree(dst,out)
    exact(out/"DAILY_LIVE_CAPTURE.mp4",r["capture_sha256"]);exact(out/"LIVE_CAPTURE_QA.json",sha(dst/"LIVE_CAPTURE_QA.json"))
    for name,h in r["source_sha256"].items():exact(out/name,h)
    (out/"RETRY_QA.json").write_text(json.dumps({"attempts":i,"failures":logs,"source_sha256":sha(Path(__file__)),"adopted_after_copy_failure":adopted,"capture_report_sha256":sha(out/"LIVE_CAPTURE_QA.json"),"release_authorized":False},indent=2)+"\n",encoding="utf8")
def run(topic,narration,out,ffmpeg,attempts=3):
    need(type(attempts) is int and 1<=attempts<=3,"attempt count")
    out=out.absolute();need(not out.exists(),"output exists")
    lock=Path(tempfile.gettempdir())/"flowminute-dedicated-capture-rc14.lock";lock.mkdir()
    logs=[]
    try:
        for i in range(1,attempts+1):
            dst=out.with_name(out.name+f".attempt-{i}")
            need(not dst.exists(),"attempt directory exists")
            cmd=[sys.executable,str(D/"capture_gdi_rc13p4.py"),"--topic",str(topic.absolute()),"--narration",str(narration.absolute()),"--out",str(dst),"--ffmpeg",ffmpeg]
            try:subprocess.run(cmd,cwd=D,check=True,timeout=600)
            except subprocess.CalledProcessError:
                f=dst/"FAILURE_QA.json";need(f.is_file(),"no failure evidence; do not retry")
                r=load(f);logs.append({"attempt":i,"failure_sha256":sha(f),"error":r["error"]})
                need(r["release_authorized"] is False and r["error"] in TRANSIENT and i<attempts,"capture blocked; retained failures")
                time.sleep(2);continue
            finalize(topic,narration,out,dst,i,logs)
            return
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--topic",type=Path,required=True);p.add_argument("--narration",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--ffmpeg",required=True);p.add_argument("--adopt-accepted-attempt",type=Path);a=p.parse_args()
    if a.adopt_accepted_attempt is not None:finalize(a.topic,a.narration,a.out,a.adopt_accepted_attempt,1,[],True)
    else:run(a.topic,a.narration,a.out,a.ffmpeg)
