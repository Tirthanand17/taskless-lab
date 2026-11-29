"""Full mixed-backend December 2 review audit, preserving accepted RC15 Shorts."""
import argparse,shutil
from pathlib import Path
from production_review_rc6 import sha,exact,need,inspect_video,inspect_audio
from run_headless_rc15 import selected,render_check as old_render,capture_check as old_capture
from run_monotonic_rc16 import D,load,render_check,capture_check
from audit_headless_rc15 import check_revision
from run_daily_rc10 import save
def audit(source,work,anchor,original,corrected,out,ffmpeg):
    r,rows=selected(source,anchor);day=r["day"]
    j=load(work/"RC15_STATE.json")
    need(j["identity"]=={"day":day,"selection_sha256":sha(anchor),"runner_sha256":sha(D/"run_headless_rc15.py")},"original journal")
    prior=load(D/"RC15_SHORTS_REVIEW_QA.json")
    prior_rows={x["topic"]:x for x in prior["items"]}
    items=[]
    # Validate everything before preparing the destination.
    for row in rows:
        k=row["topic"]
        if k=="sum_empty":
            review=check_revision(source,work,original,corrected,row,anchor)
            f=corrected;cap=f/"capture-rc16";p=f/"render-rc16"
            result=render_check(f,row,day,cap,p);c=capture_check(f,k,cap)
            mode="monotonic_xcb_numeric_revision"
        else:
            f=work/k;cap=f/"capture";p=f/"render"
            for name in ("topic.json","narration_spec.json","experiment.json"):exact(f/name,sha(source/k/name))
            for stage,file in (("audio","NARRATION_REVIEW_QA.json"),("capture","LIVE_CAPTURE_QA.json"),("render","NEW_SHORT_QA.json")):
                x=j["stages"][k+"/"+stage];need(x["status"]=="COMPLETE","short checkpoint");exact(f/stage/file,x["sha256"])
            result=old_render(f,row,day);c=old_capture(f,k)
            need(all(result[a]==prior_rows[k][a] for a in ("video_sha256","capture_sha256","narration_sha256","render_report_sha256")),"previously accepted short changed")
            mode="adopted_exact_rc15_short"
        fmt=row["format"];v=p/("NEW_DAILY_"+fmt.upper()+"_REVIEW.mp4");report=load(p/("NEW_"+fmt.upper()+"_QA.json"))
        receipt=load(p/"CAPTURE_RECEIPT.json");exact(f/"experiment.json",receipt["fixture_sha256"])
        inspect_video(v,report["resolution"],30,report["frames"],ffmpeg,True)
        need(inspect_audio(v,ffmpeg,report["frames"]*1600)==report["audio"],"independent audio verification")
        inspect_video(cap/"DAILY_LIVE_CAPTURE.mp4",c["dimensions"],c["fps"],c["frames"],ffmpeg,False)
        n=load(f/"audio/NARRATION_REVIEW_QA.json");exact(f/"audio/captions.srt",n["captions_sha256"])
        items.append((v,f/"audio/captions.srt",{**result,"title":row["title"],"mode":mode,"video_relative_path":k+"/video.mp4","capture_method":c["method"],"capture_frames":c["frames"],"max_sample_lag_seconds":c["max_sample_lag_seconds"],"capture_report_sha256":sha(cap/"LIVE_CAPTURE_QA.json"),"narration_report_sha256":sha(f/"audio/NARRATION_REVIEW_QA.json"),"captions_sha256":n["captions_sha256"],"slot":row["slot"]}))
    entries=[x[2] for x in items]
    for field in ("video_sha256","capture_sha256","narration_sha256"):need(len({x[field] for x in entries})==3,"duplicate "+field)
    result={"version":"1.0.0-rc16","day":day,"selection_sha256":sha(anchor),"source_sha256":sha(Path(__file__)),"prior_shorts_report_sha256":sha(D/"RC15_SHORTS_REVIEW_QA.json"),"numeric_revision_sha256":sha(corrected/"NUMERIC_REVIEW_QA.json"),"items":entries,"verified_frames":sum(x["frames"] for x in entries),"headless_capture_frames":sum(x["capture_frames"] for x in entries),"complete_daily_batch":True,"automatic_full_batch_verified":False,"release_ready_count":0,"live_inventory_complete":False,"youtube_uploads":0,"youtube_schedules":0}
    if out.exists():need(load(out/"RC16_REVIEW_QA.json")==result,"review manifest changed")
    else:out.mkdir(parents=True)
    for v,srt,row in items:
        dest=out/row["topic"];dest.mkdir(exist_ok=True)
        for src,name,h in [(v,"video.mp4",row["video_sha256"]),(srt,"captions.srt",row["captions_sha256"])]:
            if not (dest/name).exists():shutil.copyfile(src,dest/name)
            exact(dest/name,h)
    if not (out/"RC16_REVIEW_QA.json").exists():save(out/"RC16_REVIEW_QA.json",result)
    print(result,flush=True);return result
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","workspace","anchor","original","corrected","out"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--ffmpeg",required=True);a=p.parse_args();audit(a.source,a.workspace,a.anchor,a.original,a.corrected,a.out,a.ffmpeg)
