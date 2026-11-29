"""Assemble RC13 review-only animated output manifest from exact existing media."""
import argparse,json
from pathlib import Path
from animate_results_rc13 import geometry,KEYS,D,load
from production_review_rc6 import sha,exact,need
from run_generic_rc12 import selection,render_check
from run_daily_rc10 import save
def audit(w,out):
    w=w.absolute();b=load(w/"GENERIC_BATCH_QA.json");rows=[]
    for t,base in zip(selection(w,b["day"]),b["slots"]):
        key=t["topic"];need(key in KEYS and base["topic"]==key,"topic order")
        f=w/key;old=(w/base["video_relative_path"]).parent;fmt=t["format"].upper()
        verified=render_check(f,t,b["day"],old);need(all(verified[k]==base[k] for k in verified),"base changed")
        p=f/"animation-rc13";r=load(p/"RC13_ANIMATION_QA.json");oldr=load(old/f"NEW_{fmt}_QA.json")
        video=p/f"RC13_ANIMATED_{fmt}.mp4"
        exact(video,r["video_sha256"]);exact(D/"animate_results_rc13.py",r["source_sha256"])
        need(r["prior_batch_sha256"]==sha(w/"GENERIC_BATCH_QA.json") and r["prior_report_sha256"]==base["render_report_sha256"] and r["prior_sha256"]==base["video_sha256"] and r["capture_sha256"]==base["capture_sha256"],"prior identity")
        need(r["topic"]==key and r["frames"]==base["frames"] and r["source_rect"]==geometry(oldr) and r["video_sha256"]!=r["prior_sha256"],"new identity")
        need(r["pcm_identical"] is True and r["full_decode_pass"] is True and r["release_authorized"] is False and r["human_playback_approved"] is False and r["audio"]==oldr["audio"],"review gate")
        need(len(r["motion_checks"])==6 and all(x["delta"]>.3 for x in r["motion_checks"]) and len(r["source_checks"])==7 and all(x["source_error"]<4 and x["caption_error"]<4 for x in r["source_checks"]),"visual gate")
        rows.append({"topic":key,"format":t["format"],"frames":r["frames"],"video_relative_path":video.relative_to(w).as_posix(),"video_sha256":r["video_sha256"],"animation_report_sha256":sha(p/"RC13_ANIMATION_QA.json"),"prior_video_sha256":r["prior_sha256"],"release_authorized":False,"disposition":"HOLD_NOT_SCHEDULED"})
    need(len({x["video_sha256"] for x in rows})==3,"duplicate media")
    result={"version":"1.0.0-rc13-phase1","day":b["day"],"prior_batch_sha256":sha(w/"GENERIC_BATCH_QA.json"),"audit_source_sha256":sha(Path(__file__)),"slots":rows,"verified_frames":sum(x["frames"] for x in rows),"motion_checks":18,"sampled_source_checks":21,"release_ready_count":0,"live_inventory_complete":False,"scheduler_verified":False,"youtube_uploads":0,"youtube_schedules":0}
    need(not out.exists(),"new audit report required");save(out,result)
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--workspace",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();audit(a.workspace,a.output)
