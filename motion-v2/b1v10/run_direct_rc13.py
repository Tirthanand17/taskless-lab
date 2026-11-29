"""December 1 direct-animation review runner; exact adoption of extended UNION."""
import argparse,copy,shutil,subprocess,sys
from pathlib import Path
from production_review_rc6 import exact,sha,need
from select_topics_rc12 import D,load,steps
from run_generic_rc12 import selection
from run_daily_rc10 import audio_check,save,spec
from autopilot.branch1_recovery import verify_capture
from autopilot.daily_cloud_plan import PUBLISH_SLOTS
from scripts.publish_youtube import approval_allows_exact_video
from audit_gdi_union_rc13 import capture_check as union_capture
SCRIPTS={
"counter_difference":["Where did the deficit go?","We remove more than we started with.","The subtraction operator keeps positive counts only.","Use the subtract method instead.","Now the deficit is visible.","Choose the operation that matches your goal."],
"partition_text":["This split made too many pieces.","The text contains repeated separators.","A regular split divides at each match.","Partition separates at the first match.","The rest stays together.","Without a match, the remaining parts are empty."]
}
def prepare(source,work):
    exact(source/"SELECTION_QA.json",sha(D/"RC12_1201_SELECTION_QA.json"))
    rows=selection(source,"2026-12-01")
    work.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(source/"SELECTION_QA.json",work/"SELECTION_QA.json")
    for t in rows:
        k=t["topic"]
        if k not in SCRIPTS:continue
        f=work/k;f.mkdir()
        old=load(source/k/"topic.json");new=copy.deepcopy(old)
        for s,line in zip(new["scenes"],SCRIPTS[k]):s[2]=line
        save(f/"topic.json",new);save(f/"narration_spec.json",spec(new));shutil.copyfile(source/k/"experiment.json",f/"experiment.json")
        need(steps(new)==t["experiment"],"changed experiment")
        save(f/"EDITORIAL_QA.json",{"topic":k,"original_topic_sha256":t["topic_sha256"],"original_spec_sha256":t["spec_sha256"],"topic_sha256":sha(f/"topic.json"),"spec_sha256":sha(f/"narration_spec.json"),"release_authorized":False})
def check_topic(source,work,row):
    k=row["topic"];f=work/k;old=load(source/k/"topic.json");new=copy.deepcopy(old)
    for s,line in zip(new["scenes"],SCRIPTS[k]):s[2]=line
    e=load(f/"EDITORIAL_QA.json")
    need(e=={"topic":k,"original_topic_sha256":row["topic_sha256"],"original_spec_sha256":row["spec_sha256"],"topic_sha256":sha(f/"topic.json"),"spec_sha256":sha(f/"narration_spec.json"),"release_authorized":False},"editorial receipt")
    need(load(f/"topic.json")==new and load(f/"narration_spec.json")==spec(new) and load(f/"experiment.json")==steps(new)==row["experiment"],"topic identity")
def capture_check(f,key):
    cap=f/"capture";c=load(cap/"LIVE_CAPTURE_QA.json")
    need(c["topic"]==key and c["continuous"] is True and c["release_authorized"] is False,"capture scope")
    need(c["capture_backend"]=="Win32 PrintWindow dedicated HWND; reusable bitmap; raw spool then encode","backend")
    need(set(c["source_sha256"])=={"capture_gdi_rc13p4.py","window_bitmap_rc13.py","live_generic_rc12.py","select_topics_rc12.py"},"source set")
    for n,h in c["source_sha256"].items():exact(D/n,h);exact(cap/n,h)
    exact(cap/"DAILY_LIVE_CAPTURE.mp4",c["capture_sha256"]);exact(f/"topic.json",c["topic_sha256"]);exact(f/"audio/NARRATION_REVIEW_QA.json",c["narration_report_sha256"])
    need([x["result"] for x in c["events"]]==[x["result"] for x in steps(load(f/"topic.json"))],"fixture result")
    need(c["transient_blank_frames"]==[] and c["max_sample_lag_seconds"]<.35 and not (cap/"window.rgb").exists() and not (cap/"FAILURE_QA.json").exists(),"capture failure")
    return c
def check_render(f,row):
    k=row["topic"];n=audio_check(f);c=capture_check(f,k);p=f/"render";r=load(p/"NEW_SHORT_QA.json");b=load(p/"CREATIVE_BRIEF.json");v=p/"NEW_DAILY_SHORT_REVIEW.mp4"
    for file,h in [(v,r["mp4_sha256"]),(f/"topic.json",r["topic_sha256"]),(f/"audio/NARRATION_REVIEW_QA.json",r["narration_report_sha256"]),(f/"capture/LIVE_CAPTURE_QA.json",r["capture_report_sha256"]),(p/"CREATIVE_BRIEF.json",r["creative_brief_sha256"]),(p/"CAPTURE_RECEIPT.json",r["receipt_sha256"]),(D/"render_generic_rc13p3.py",r["render_source_sha256"]),(D/"visual_rc13p2.py",r["visual_source_sha256"]),(D/"animate_results_rc13.py",r["animation_dependency_sha256"]),(D/"polish_long_rc11.py",r["landscape_caption_source_sha256"]),(D/"polish_shorts_rc11.py",r["design_dependency_sha256"])]:exact(file,h)
    need(r["topic"]==k and r["episode_id"]==b["episode_id"]=="fm_20261201_"+k+"_short" and b["title"]==row["title"] and r["spec_sha256"]==n["spec_sha256"] and r["capture_sha256"]==c["capture_sha256"],"media identity")
    need(r["identity"]==verify_capture(b,f/"capture/DAILY_LIVE_CAPTURE.mp4",p/"CAPTURE_RECEIPT.json",windows_evidence=f/"capture/LIVE_CAPTURE_QA.json"),"receipt")
    need(n["all_exact_token_matches"] is True and r["full_decode_pass"] is True and r["release_authorized"] is False and r["human_playback_approved"] is False and r["frames"]==n["frames_at_30fps"] and r["audio"]["decoded_samples"]==r["frames"]*1600 and r["audio"]["clipped_samples"]==0,"technical hold")
    x,y,w,h=r["display_rect"];need(r["resolution"]==[1080,1920] and r["fps"]==30 and y==902 and 0<=x<=1080-w and y+h<=1920,"display bounds")
    need(r["caption_font_px"]==58 and len(r["motion_checks"])==6 and all(m["delta"]>.3 for m in r["motion_checks"]) and len(r["observed"])>=7 and all(m["error"]<4 for m in r["observed"]),"visual hold")
    need(not approval_allows_exact_video({"approved_video_sha256":sha(v)},sha(v)),"unsigned release")
    return {"video_sha256":sha(v),"capture_sha256":c["capture_sha256"],"narration_sha256":n["narration_sha256"],"frames":r["frames"],"duration_seconds":r["duration_seconds"],"report_sha256":sha(p/"NEW_SHORT_QA.json"),"video_relative_path":v.relative_to(f.parent).as_posix()}
def adopt_union(u,work):
    a=load(u/"RC13_UNION_GDI_AUDIT_QA.json");exact(u/"RC13_UNION_GDI_AUDIT_QA.json",sha(D/"RC13_UNION_GDI_AUDIT_QA.json"))
    c=union_capture(u,u/"capture-gdi-r6");n=audio_check(u);p=u/"render-gdi-final";v=p/"NEW_DAILY_LONG_REVIEW.mp4";exact(v,a["video_sha256"]);exact(p/"NEW_LONG_QA.json",a["render_report_sha256"])
    need(a["release_authorized"] is False and a["human_playback_approved"] is False,"union approval")
    # Only copy the already verified final video; original artifacts stay where they are.
    dst=work/"union_duplicates";dst.mkdir(exist_ok=True);final=dst/v.name
    if not final.exists():shutil.copyfile(v,final)
    exact(final,a["video_sha256"])
    return {"video_sha256":a["video_sha256"],"capture_sha256":c["capture_sha256"],"narration_sha256":n["narration_sha256"],"frames":a["frames"],"duration_seconds":a["duration_seconds"],"report_sha256":a["render_report_sha256"],"video_relative_path":final.relative_to(work).as_posix()}
def run(source,work,union,assets,ffmpeg,recover_from=None):
    source=source.absolute();work=work.absolute();union=union.absolute()
    lock=work.with_name(work.name+".lock");lock.mkdir()
    try:
        exact(source/"SELECTION_QA.json",sha(D/"RC12_1201_SELECTION_QA.json"));rows=selection(source,"2026-12-01")
        if not work.exists():
            prepare(source,work)
            if recover_from is not None:
                old=recover_from.absolute();key="counter_difference";f=work/key
                exact(old/"SELECTION_QA.json",sha(work/"SELECTION_QA.json"))
                for name in ("topic.json","narration_spec.json","EDITORIAL_QA.json"):exact(old/key/name,sha(f/name))
                audio_check(old/key)
                shutil.copytree(old/key/"audio",f/"audio")
                audio_check(f)
                rr={"topic":key,"audio_report_sha256":sha(f/"audio/NARRATION_REVIEW_QA.json"),"failed_capture_sha256":sha(old/key/"capture/FAILURE_QA.json"),"release_authorized":False}
                if (old/key/"render-standalone/NEW_SHORT_QA.json").is_file():
                    shutil.copytree(old/key/"capture-standalone",f/"capture")
                    shutil.copytree(old/key/"render-standalone",f/"render")
                    row=next(x for x in rows if x["topic"]==key)
                    c=check_render(f,row)
                    rr.update(capture_report_sha256=sha(f/"capture/LIVE_CAPTURE_QA.json"),render_report_sha256=c["report_sha256"])
                save(work/"RECOVERY_QA.json",rr)
        exact(work/"SELECTION_QA.json",sha(source/"SELECTION_QA.json"))
        ident={"day":"2026-12-01","selection_sha256":sha(work/"SELECTION_QA.json"),"runner_sha256":sha(Path(__file__))}
        state=work/"RC13_STATE.json";j=load(state) if state.exists() else {"identity":ident,"stages":{}}
        need(j["identity"]==ident,"journal identity")
        if not state.exists() and (work/"RECOVERY_QA.json").exists():
            rr=load(work/"RECOVERY_QA.json");h=sha(work/"counter_difference/audio/NARRATION_REVIEW_QA.json")
            need(rr["audio_report_sha256"]==h and rr["release_authorized"] is False,"recovery identity")
            j["stages"]["counter_difference/audio"]={"status":"COMPLETE","sha256":h}
            if "render_report_sha256" in rr:
                for stage,field in (("capture","capture_report_sha256"),("render","render_report_sha256")):
                    j["stages"]["counter_difference/"+stage]={"status":"COMPLETE","sha256":rr[field]}
            save(state,j)
        output=[]
        for row,slot in zip(rows,PUBLISH_SLOTS):
            key=row["topic"];f=work/key
            if key=="union_duplicates":
                result=adopt_union(union,work);mode="adopted_exact_verified_union"
            else:
                check_topic(source,work,row);mode="recovered_verified_standalone" if key=="counter_difference" and (work/"RECOVERY_QA.json").exists() and "render_report_sha256" in load(work/"RECOVERY_QA.json") else "generated"
                for stage in ("audio","capture","render"):
                    jid=key+"/"+stage;dst=f/stage;old=j["stages"].get(jid)
                    if old and old["status"]=="COMPLETE":need(dst.is_dir(),"completed directory absent")
                    else:
                        need(not dst.exists(),"partial stage preserved; explicit recovery required")
                        j["stages"][jid]={"status":"RUNNING"};save(state,j)
                    try:
                        if not old or old["status"]!="COMPLETE":
                            cmd={"audio":["narration_daily_rc9.py","--spec",f/"narration_spec.json","--assets",assets,"--ffmpeg",ffmpeg,"--output",dst],"capture":["capture_gdi_rc13p4.py","--topic",f/"topic.json","--narration",f/"audio/NARRATION_REVIEW_QA.json","--out",dst,"--ffmpeg",ffmpeg],"render":["render_generic_rc13p3.py","--topic",key,"--day","2026-12-01","--folder",f,"--capture",f/"capture","--out",dst,"--ffmpeg",ffmpeg]}[stage]
                            subprocess.run([sys.executable,*map(str,cmd)],cwd=D,check=True,timeout=900)
                        if stage=="audio":audio_check(f);h=sha(dst/"NARRATION_REVIEW_QA.json")
                        elif stage=="capture":capture_check(f,key);h=sha(dst/"LIVE_CAPTURE_QA.json")
                        else:result=check_render(f,row);h=result["report_sha256"]
                        if old and old["status"]=="COMPLETE":need(old["sha256"]==h,"checkpoint changed")
                        j["stages"][jid]={"status":"COMPLETE","sha256":h};save(state,j);print("VERIFIED "+jid,flush=True)
                    except Exception:
                        if not old or old["status"]!="COMPLETE":j["stages"][jid]={"status":"FAILED"};save(state,j)
                        raise
            output.append({**result,"topic":key,"title":row["title"],"format":row["format"],"slot":slot[0],"reference_local_time":slot[2],"mode":mode,"release_authorized":False})
        for field in ("video_sha256","capture_sha256","narration_sha256"):need(len({x[field] for x in output})==3,"duplicate "+field)
        result={**ident,"version":"1.0.0-rc13-phase4","slots":output,"generated_stages":6-(3 if (work/"RECOVERY_QA.json").exists() and "render_report_sha256" in load(work/"RECOVERY_QA.json") else 1 if (work/"RECOVERY_QA.json").exists() else 0),"recovered_stages":3 if (work/"RECOVERY_QA.json").exists() and "render_report_sha256" in load(work/"RECOVERY_QA.json") else 1 if (work/"RECOVERY_QA.json").exists() else 0,"adopted_verified_videos":1,"release_ready_count":0,"live_inventory_complete":False,"scheduler_verified":False,"youtube_uploads":0,"youtube_schedules":0}
        out=work/"RC13_BATCH_QA.json"
        if out.exists():need(load(out)==result,"batch changed")
        else:save(out,result)
        print("COMPLETE",flush=True);return result
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--workspace",type=Path,required=True);p.add_argument("--union",type=Path,required=True);p.add_argument("--assets",type=Path,required=True);p.add_argument("--ffmpeg",required=True);p.add_argument("--recover-from",type=Path);a=p.parse_args();run(a.source,a.workspace,a.union,a.assets,a.ffmpeg,a.recover_from)
