"""Run tamper checks against actual RC16 local evidence, without mutating it."""
import argparse,copy,json,shutil,tempfile
from pathlib import Path
from production_review_rc6 import sha,need
from run_daily_rc10 import save
from autopilot.branch1_monotonic_capture_rc16 import verify,SOURCES
def run(folder,out):
    cap=folder/"capture-rc16";rend=folder/"render-rc16";video=cap/"DAILY_LIVE_CAPTURE.mp4";fixture=folder/"experiment.json"
    brief=json.loads((rend/"CREATIVE_BRIEF.json").read_text("utf8"));r=json.loads((rend/"CAPTURE_RECEIPT.json").read_text("utf8"));e=json.loads((cap/"LIVE_CAPTURE_QA.json").read_text("utf8"))
    verify(brief,video,rend/"CAPTURE_RECEIPT.json",cap/"LIVE_CAPTURE_QA.json",fixture)
    results={}
    for kind in ("clock","clock_order","event","source","approval","method","frame_count","fixture_hash","unknown_field"):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);a=copy.deepcopy(r);v=copy.deepcopy(e)
            for name in SOURCES:shutil.copyfile(cap/name,p/name)
            if kind=="clock":v["capture_times_seconds"][100]+=.5
            if kind=="clock_order":v["capture_times_seconds"][5]=v["capture_times_seconds"][4]
            if kind=="event":v["events"][0]["result"]="invented"
            if kind=="source":(p/"capture_monotonic_rc16.py").write_text("tampered",encoding="utf8")
            if kind=="approval":a["release_approved"]=True
            if kind=="method":a["capture_method"]="xvfb_xterm_ffmpeg_live"
            if kind=="frame_count":v["frames"]-=1
            if kind=="fixture_hash":a["fixture_sha256"]="0"*64
            if kind=="unknown_field":a["unexpected"]=True
            save(p/"evidence.json",v);a["evidence_sha256"]=sha(p/"evidence.json");save(p/"receipt.json",a)
            try:verify(brief,video,p/"receipt.json",p/"evidence.json",fixture)
            except ValueError as ex:results[kind]=str(ex)
            else:raise AssertionError("accepted tampering "+kind)
    need(not out.exists(),"output exists")
    save(out,{"version":"1.0.0-rc16","source_sha256":sha(Path(__file__)),"capture_report_sha256":sha(cap/"LIVE_CAPTURE_QA.json"),"receipt_sha256":sha(rend/"CAPTURE_RECEIPT.json"),"actual_media_positive_check":True,"rejections":results,"release_authorized":False})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--folder",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();run(a.folder,a.out)
