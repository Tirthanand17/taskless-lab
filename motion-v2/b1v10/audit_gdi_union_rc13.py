"""Verify the extended UNION lesson's local selection, script, and direct animation output."""
import argparse,copy,json
from pathlib import Path
from production_review_rc6 import exact,sha,need
from extend_union_rc13 import SCRIPT
from select_topics_rc12 import D,load,steps
from run_daily_rc10 import spec,audio_check,save

from autopilot.branch1_recovery import verify_capture
from scripts.publish_youtube import approval_allows_exact_video
def capture_check(f,cap):
    c=load(cap/"LIVE_CAPTURE_QA.json")
    need(c["topic"]=="union_duplicates" and c["continuous"] is True and c["release_authorized"] is False,"capture scope")
    need(c["capture_backend"]=="Win32 PrintWindow dedicated HWND; reusable bitmap; raw spool then encode","capture backend")
    need(set(c["source_sha256"])=={"capture_gdi_rc13.py","window_bitmap_rc13.py","live_generic_rc12.py","select_topics_rc12.py"},"source set")
    for n,h in c["source_sha256"].items():exact(D/n,h);exact(cap/n,h)
    exact(cap/"DAILY_LIVE_CAPTURE.mp4",c["capture_sha256"]);exact(f/"topic.json",c["topic_sha256"]);exact(f/"audio/NARRATION_REVIEW_QA.json",c["narration_report_sha256"])
    need([x["result"] for x in c["events"]]==[x["result"] for x in steps(load(f/"topic.json"))],"fixture result")
    need(c["transient_blank_frames"]==[] and c["max_sample_lag_seconds"]<.35 and not (cap/"window.rgb").exists() and not (cap/"FAILURE_QA.json").exists(),"capture failure or incomplete spool")
    return c
def audit(source,f,cap,p,out):
    selection=load(source/"SELECTION_QA.json");exact(source/"SELECTION_QA.json",sha(D/"RC12_1201_SELECTION_QA.json"))
    row=next(t for t in selection["selected"] if t["topic"]=="union_duplicates");old=source/"union_duplicates"
    exact(old/"topic.json",row["topic_sha256"]);exact(old/"narration_spec.json",row["spec_sha256"])
    e=load(f/"EXTENDED_LESSON_QA.json");t=copy.deepcopy(load(old/"topic.json"))
    for s,line in zip(t["scenes"],SCRIPT):s[2]=line
    need(e["release_authorized"] is False and e["selection_sha256"]==sha(source/"SELECTION_QA.json") and e["original_topic_sha256"]==row["topic_sha256"] and e["original_spec_sha256"]==row["spec_sha256"],"extension identity")
    exact(D/"extend_union_rc13.py",e["script_source_sha256"]);exact(f/"topic.json",e["topic_sha256"]);exact(f/"narration_spec.json",e["spec_sha256"]);exact(f/"experiment.json",e["experiment_sha256"])
    need(load(f/"topic.json")==t and load(f/"narration_spec.json")==spec(t) and load(f/"experiment.json")==steps(t)==row["experiment"],"extension scope")
    n=audio_check(f);c=capture_check(f,cap);r=load(p/"NEW_LONG_QA.json");b=load(p/"CREATIVE_BRIEF.json");v=p/"NEW_DAILY_LONG_REVIEW.mp4"
    for file,h in [(v,r["mp4_sha256"]),(f/"topic.json",r["topic_sha256"]),(f/"audio/NARRATION_REVIEW_QA.json",r["narration_report_sha256"]),(cap/"LIVE_CAPTURE_QA.json",r["capture_report_sha256"]),(p/"CREATIVE_BRIEF.json",r["creative_brief_sha256"]),(p/"CAPTURE_RECEIPT.json",r["receipt_sha256"]),(D/"render_generic_rc13p3.py",r["render_source_sha256"]),(D/"visual_rc13p2.py",r["visual_source_sha256"]),(D/"animate_results_rc13.py",r["animation_dependency_sha256"]),(D/"polish_long_rc11.py",r["landscape_caption_source_sha256"]),(D/"polish_shorts_rc11.py",r["design_dependency_sha256"])]:exact(file,h)
    need(r["topic"]==c["topic"]=="union_duplicates" and r["episode_id"]==b["episode_id"]=="fm_20261201_union_duplicates_long" and r["spec_sha256"]==n["spec_sha256"] and r["capture_sha256"]==c["capture_sha256"],"media identity")
    need(r["identity"]==verify_capture(b,cap/"DAILY_LIVE_CAPTURE.mp4",p/"CAPTURE_RECEIPT.json",windows_evidence=cap/"LIVE_CAPTURE_QA.json"),"capture verification")
    need(n["all_exact_token_matches"] is True and r["full_decode_pass"] is True and r["release_authorized"] is False and r["human_playback_approved"] is False and r["duration_seconds"]>=90 and r["frames"]==n["frames_at_30fps"] and r["audio"]["decoded_samples"]==r["frames"]*1600 and r["audio"]["clipped_samples"]==0,"technical hold")
    x,y,w,h=r["display_rect"];need(r["resolution"]==[1920,1080] and r["fps"]==30 and y==350 and 0<=x<=1920-w and y+h<=1080,"display bounds")
    need(r["caption_font_px"]==56 and len(r["motion_checks"])==6 and all(m["delta"]>.3 for m in r["motion_checks"]) and len(r["observed"])>=7 and all(m["error"]<4 for m in r["observed"]),"visual hold")
    need(not approval_allows_exact_video({"approved_video_sha256":sha(v)},sha(v)),"unsigned release")
    result={"version":"1.0.0-rc13-phase3","day":selection["day"],"topic":t["id"],"selection_sha256":sha(source/"SELECTION_QA.json"),"extension_sha256":sha(f/"EXTENDED_LESSON_QA.json"),"render_report_sha256":sha(p/"NEW_LONG_QA.json"),"audit_source_sha256":sha(Path(__file__)),"video_sha256":sha(v),"capture_report_sha256":sha(cap/"LIVE_CAPTURE_QA.json"),"capture_backend":c["capture_backend"],"capture_frames":c["frames"],"max_sample_lag_seconds":c["max_sample_lag_seconds"],"duration_seconds":r["duration_seconds"],"frames":r["frames"],"caption_font_px":r["caption_font_px"],"display_rect":r["display_rect"],"motion_checks":len(r["motion_checks"]),"prior_review_files_unchanged":True,"fresh_narration_and_capture":True,"live_inventory_complete":False,"human_playback_approved":False,"release_authorized":False,"youtube_uploads":0,"youtube_schedules":0}
    need(not out.exists(),"new report required");save(out,result);print(json.dumps(result,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--folder",type=Path,required=True);p.add_argument("--capture",type=Path,required=True);p.add_argument("--render",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();audit(a.source,a.folder,a.capture,a.render,a.output)
