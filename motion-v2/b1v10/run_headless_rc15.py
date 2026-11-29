"""Date-driven, restartable review production from an explicitly trusted selection.
Windows narration/render; WSL isolated display capture. Never publishes.
"""
import argparse,datetime,json,re,shutil,subprocess,sys
from pathlib import Path
from production_review_rc6 import sha,exact,need
from replenish_rc14 import D,BANK,load,steps,ROLES
from run_daily_rc10 import audio_check,save,spec
from capture_headless_rc15 import SOURCES
from autopilot.branch1_recovery import verify_capture
from autopilot.daily_cloud_plan import PUBLISH_SLOTS,parse_day_ist
from scripts.publish_youtube import approval_allows_exact_video
def linux_path(p):
    p=p.absolute();drive=p.drive.lower()
    need(re.fullmatch("[a-z]:",drive) is not None,"local Windows drive required")
    return "/mnt/"+drive[0]+"/"+"/".join(p.parts[1:])
def selected(source,anchor):
    report=source/"REPLENISHMENT_QA.json";exact(report,sha(anchor));r=load(report);parse_day_ist(r["day"])
    need(r["release_authorized"] is False and r["historical_duplicates"]==0 and r["bank_sha256"]==sha(D/BANK) and len(r["selected"])==3,"selection receipt")
    exact(D/"replenish_rc14.py",r["source_sha256"])
    bank={t["id"]:t for t in load(D/BANK)};rows=[]
    for row,slot in zip(r["selected"],PUBLISH_SLOTS):
        k=row["topic"];need(k in bank and row["slot"]==slot[0] and row["format"]==slot[1],"slot scope")
        t=bank[k];folder=source/k
        for file,h in (("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")):exact(folder/file,row[h])
        actual=load(folder/"topic.json")
        expected={**t,"slot":slot[0],"reference_local_time":slot[2],"scenes":[[role,h,s,"Inspect "+role+" result."] for role,h,s in zip(ROLES,t["head"],t["spoken"])]}
        need(actual==expected and row["title"]==t["title"] and load(folder/"narration_spec.json")==spec(actual) and load(folder/"experiment.json")==steps(actual)==row["experiment"],"selected identity")
        rows.append(row)
    need(len({x["topic"] for x in rows})==3,"duplicate topics")
    return r,rows
def capture_check(folder,key):
    p=folder/"capture";c=load(p/"LIVE_CAPTURE_QA.json")
    need(c["topic"]==key and c["method"]=="xvfb_xterm_ffmpeg_live" and c["capture_backend"]=="isolated Xvfb / xterm / FFmpeg x11grab" and c["continuous"] is True and c["release_authorized"] is False,"capture scope")
    need(set(c["source_sha256"])==set(SOURCES) and c["fps"]==6 and c["dimensions"]==[900,540] and c["transient_blank_frames"]==[] and c["max_sample_lag_seconds"]<.35 and len(c["capture_times_seconds"])==c["frames"] and all(abs(t-i/6)<.35 for i,t in enumerate(c["capture_times_seconds"])),"capture quality")
    for n,h in c["source_sha256"].items():exact(D/n,h);exact(p/n,h)
    for f,h in [(p/"DAILY_LIVE_CAPTURE.mp4",c["capture_sha256"]),(folder/"topic.json",c["topic_sha256"]),(folder/"audio/NARRATION_REVIEW_QA.json",c["narration_report_sha256"])]:exact(f,h)
    need([e["result"] for e in c["events"]]==[x["result"] for x in steps(load(folder/"topic.json"))] and not (p/"FAILURE_QA.json").exists(),"actual fixture result")
    return c
def render_check(folder,row,day):
    key=row["topic"];fmt=row["format"];n=audio_check(folder);c=capture_check(folder,key);p=folder/"render";r=load(p/("NEW_"+fmt.upper()+"_QA.json"));brief=load(p/"CREATIVE_BRIEF.json");v=p/("NEW_DAILY_"+fmt.upper()+"_REVIEW.mp4")
    for file,h in [(v,r["mp4_sha256"]),(folder/"topic.json",r["topic_sha256"]),(folder/"audio/NARRATION_REVIEW_QA.json",r["narration_report_sha256"]),(folder/"capture/LIVE_CAPTURE_QA.json",r["capture_report_sha256"]),(p/"CREATIVE_BRIEF.json",r["creative_brief_sha256"]),(p/"CAPTURE_RECEIPT.json",r["receipt_sha256"]),(D/"render_headless_rc15.py",r["render_source_sha256"]),(D/"visual_rc15.py",r["visual_source_sha256"]),(D/"animate_results_rc13.py",r["animation_dependency_sha256"]),(D/"polish_shorts_rc11.py",r["design_dependency_sha256"]),(D/"polish_long_rc11.py",r["landscape_caption_source_sha256"])]:exact(file,h)
    need(r["episode_id"]==brief["episode_id"]=="fm_"+day.replace("-","")+"_"+key+"_"+fmt and r["topic"]==key and brief["title"]==row["title"] and r["capture_sha256"]==c["capture_sha256"] and r["spec_sha256"]==n["spec_sha256"],"render identity")
    need(r["identity"]==verify_capture(brief,folder/"capture/DAILY_LIVE_CAPTURE.mp4",p/"CAPTURE_RECEIPT.json"),"capture receipt")
    need(n["all_exact_token_matches"] is True and r["full_decode_pass"] is True and r["release_authorized"] is False and r["human_playback_approved"] is False and r["frames"]==n["frames_at_30fps"] and r["audio"]["decoded_samples"]==r["frames"]*1600 and r["audio"]["clipped_samples"]==0,"technical hold")
    need(r["resolution"]==([1920,1080] if fmt=="long" else [1080,1920]) and r["fps"]==30 and len(r["motion_checks"])==6 and all(m["delta"]>.3 for m in r["motion_checks"]) and len(r["observed"])>=7 and all(m["error"]<4 for m in r["observed"]),"visual hold")
    need(not approval_allows_exact_video({"approved_video_sha256":sha(v)},sha(v)),"unsigned release")
    return {"topic":key,"format":fmt,"episode_id":r["episode_id"],"frames":r["frames"],"duration_seconds":r["duration_seconds"],"video_sha256":sha(v),"capture_sha256":c["capture_sha256"],"narration_sha256":n["narration_sha256"],"render_report_sha256":sha(p/("NEW_"+fmt.upper()+"_QA.json")),"video_relative_path":v.relative_to(folder.parent).as_posix(),"release_authorized":False}
def run(source,work,anchor,assets,ffmpeg,only=None,reuse_audio=False):
    source=source.absolute();work=work.absolute();r,rows=selected(source,anchor);day=r["day"]
    lock=work.with_name(work.name+".lock");lock.mkdir()
    try:
        ident={"day":day,"selection_sha256":sha(source/"REPLENISHMENT_QA.json"),"runner_sha256":sha(Path(__file__))}
        if not work.exists():
            work.mkdir()
            for row in rows:
                k=row["topic"];f=work/k;f.mkdir()
                for name in ("topic.json","experiment.json","narration_spec.json"):shutil.copyfile(source/k/name,f/name)
        state=work/"RC15_STATE.json";j=load(state) if state.exists() else {"identity":ident,"stages":{}}
        need(j["identity"]==ident,"journal identity")
        output=[]
        for row in rows:
            k=row["topic"];f=work/k
            for name in ("topic.json","experiment.json","narration_spec.json"):exact(f/name,sha(source/k/name))
            if only is not None and k!=only:continue
            for stage in ("audio","capture","render"):
                jid=k+"/"+stage;dst=f/stage;old=j["stages"].get(jid)
                if not old or old["status"]!="COMPLETE":
                    need(not dst.exists(),"partial stage retained; review required")
                    j["stages"][jid]={"status":"RUNNING"};save(state,j)
                    try:
                        if stage=="audio" and reuse_audio and (source/k/"audio/NARRATION_REVIEW_QA.json").is_file():
                            audio_check(source/k);shutil.copytree(source/k/"audio",dst)
                        else:
                            cmd={"audio":[sys.executable,str(D/"narration_daily_rc9.py"),"--spec",f/"narration_spec.json","--assets",assets,"--ffmpeg",ffmpeg,"--output",dst],"capture":["wsl.exe","-d","Ubuntu-24.04","--","python3",linux_path(D/"capture_headless_rc15.py"),"--topic",linux_path(f/"topic.json"),"--narration",linux_path(f/"audio/NARRATION_REVIEW_QA.json"),"--out",linux_path(dst)],"render":[sys.executable,str(D/"render_headless_rc15.py"),"--topic",k,"--day",day,"--folder",f,"--capture",f/"capture","--out",dst,"--ffmpeg",ffmpeg]}[stage]
                            subprocess.run(list(map(str,cmd)),cwd=D,check=True,timeout=900)
                    except Exception:
                        j["stages"][jid]={"status":"FAILED"};save(state,j);raise
                if stage=="audio":
                    n=audio_check(f);need(n["all_exact_token_matches"] is True,"narration mismatch");h=sha(dst/"NARRATION_REVIEW_QA.json")
                elif stage=="capture":capture_check(f,k);h=sha(dst/"LIVE_CAPTURE_QA.json")
                else:result=render_check(f,row,day);h=result["render_report_sha256"]
                if old and old["status"]=="COMPLETE":need(old["sha256"]==h,"completed checkpoint changed")
                j["stages"][jid]={"status":"COMPLETE","sha256":h};save(state,j);print("VERIFIED",jid,flush=True)
            output.append(result)
        if only is None:
            for field in ("video_sha256","narration_sha256","capture_sha256"):need(len({x[field] for x in output})==3,"duplicate media")
            result={**ident,"version":"1.0.0-rc15","slots":output,"release_ready_count":0,"live_inventory_complete":False,"scheduler_verified":False,"youtube_uploads":0,"youtube_schedules":0}
            report=work/"RC15_BATCH_QA.json"
            if report.exists():need(load(report)==result,"batch changed")
            else:save(report,result)
        print("REVIEW COMPLETE",len(output),flush=True)
        return output
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("source","workspace","anchor","assets"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--ffmpeg",required=True);p.add_argument("--only",choices=["zip_mismatch","sum_empty","dict_none"]);p.add_argument("--reuse-audio",action="store_true");a=p.parse_args()
    run(a.source,a.workspace,a.anchor,a.assets,a.ffmpeg,a.only,a.reuse_audio)
