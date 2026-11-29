"""RC17 batch recovery and independent audit.
Continue safe, independent topics after known narration failure; never authorize release.
"""
import argparse,copy,shutil
from pathlib import Path
import numpy as np
from production_review_rc6 import sha,exact,need,inspect_video,inspect_audio
from run_monotonic_rc19 import D,load,selected,render_check,run
from repair_scene_rc19 import ALTERNATIVES,checked_audio,repair,alternative_for
from repair_multi_rc19 import repair as repair_multi,verify as verify_multi
import subprocess,sys
from run_monotonic_rc19 import capture_with_retry
from narration_daily_rc9 import normalized
from run_daily_rc10 import save,spec
from replenish_rc19 import steps
def verified_repair(source,anchor,work,row,f):
    k=row["topic"];old=work/k;role,options=alternative_for(k,load(old/"audio/NARRATION_REVIEW_QA.json"))
    for name,h in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(old/name,row[h])
    p=f/"SCENE_REPAIR_QA.json";a=load(p)
    need(a["schema"]=="FLOWMINUTE_RC19_SCENE_REPAIR_V1" and a["topic"]==k and a["role"]==role and a["selection_sha256"]==sha(anchor) and a["original_topic_sha256"]==row["topic_sha256"] and a["release_authorized"] is False,"repair scope")
    exact(D/"repair_scene_rc19.py",a["source_sha256"]);exact(old/"audio/NARRATION_REVIEW_QA.json",a["original_report_sha256"]);exact(f/"topic.json",a["topic_sha256"]);exact(f/"narration_spec.json",a["spec_sha256"]);exact(f/"audio/NARRATION_REVIEW_QA.json",a["derived_report_sha256"])
    orig=load(old/"audio/NARRATION_REVIEW_QA.json");der=load(f/"audio/NARRATION_REVIEW_QA.json")
    tracks,words=checked_audio(old/"audio",old/"narration_spec.json",orig);newtracks,newwords=checked_audio(f/"audio",f/"narration_spec.json",der)
    need([x["id"] for x in orig["scene_timeline"] if not x["exact_token_match"]]==[role],"original failure scope")
    t=load(old/"topic.json");i=next(i for i,x in enumerate(t["scenes"]) if x[0]==role)
    attempts=a["attempts"];need(1<=len(attempts)<=3 and [x["attempt"] for x in attempts]==list(range(1,len(attempts)+1)),"repair attempts")
    for j,x in enumerate(attempts):
        d=f/f"attempt-{j+1}";exact(d/"audio/NARRATION_REVIEW_QA.json",x["report_sha256"])
        q=load(d/"audio/NARRATION_REVIEW_QA.json");qtracks,qwords=checked_audio(d/"audio",d/"spec.json",q)
        cfg=spec(t);cfg["scenes"]=[cfg["scenes"][i]];cfg["scenes"][0]["text"]=options[j]
        need(load(d/"spec.json")==cfg and x["text"]==options[j] and len(q["scene_timeline"])==1 and q["model_sha256"]==orig["model_sha256"] and q["voices_sha256"]==orig["voices_sha256"],"replacement scope")
        passed=q["all_exact_token_matches"] is True and q["asr_screen_pass"] is True and (role!="hook" or q["frames_at_30fps"]<=60)
        need(x["accepted"]==passed==(j==len(attempts)-1),"replacement acceptance")
    t["scenes"][i][2]=attempts[-1]["text"];need(load(f/"topic.json")==t and load(f/"narration_spec.json")==spec(t) and load(f/"experiment.json")==row["experiment"]==steps(t),"revised topic scope")
    need(der["review_derivation"]=="actual_single_scene_regeneration_with_original_observed_words_rebased" and der["original_report_sha256"]==a["original_report_sha256"] and der["replacement_report_sha256"]==attempts[-1]["report_sha256"] and der["derivation_source_sha256"]==a["source_sha256"] and der["all_exact_token_matches"] is True and der["asr_screen_pass"] is True and der["release_authorized"] is False,"derived report")
    for j,(x,y) in enumerate(zip(orig["scene_timeline"],der["scene_timeline"])):
        before=q["scene_timeline"][0] if j==i else x
        ws=qwords[0] if j==i else words[j]
        need(np.array_equal(newtracks[j],qtracks[0] if j==i else tracks[j]),"PCM changed")
        delta=(y["start_frame"]-before["start_frame"])/30
        need(newwords[j]==[{**w,"start":round(w["start"]+delta,6),"end":round(w["end"]+delta,6)} for w in ws],"observed word timing changed")
        need(all(y[k]==before[k] for k in before if k not in ("start_frame","end_frame")) and normalized(y["expected"])==normalized(y["recognized"]),"scene evidence changed")
    need(a["preserved_scene_hashes"]==[x["wav_sha256"] for j,x in enumerate(orig["scene_timeline"]) if j!=i],"preserved scene hashes")
    return a
def finish_multi(source,anchor,work,row,f,assets,ffmpeg):
    k=row["topic"]
    if not f.exists():repair_multi(source,anchor,work,k,f,assets,ffmpeg)
    verify_multi(source,anchor,work,k,f)
    if not (f/"capture").exists():capture_with_retry(f,k)
    if not (f/"render").exists():
        r,_=selected(source,anchor)
        subprocess.run([sys.executable,str(D/"render_monotonic_rc19.py"),"--topic",k,"--day",r["day"],"--folder",str(f),"--capture",str(f/"capture"),"--out",str(f/"render"),"--ffmpeg",ffmpeg],cwd=D,check=True,timeout=900)
    render_check(f,row,selected(source,anchor)[0]["day"])
def batch(source,anchor,work,recovery,out,assets,ffmpeg,adopt_only=False):
    r,rows=selected(source,anchor);day=r["day"];items=[];failures=[]
    out.mkdir(parents=True,exist_ok=False)
    recovery.mkdir(parents=True,exist_ok=True)
    for row in rows:
        k=row["topic"];f=work/k;mode="normal"
        try:
            if not adopt_only:
                try:run(source,work,anchor,assets,ffmpeg,only=k)
                except Exception:
                    j=load(work/"RC19_STATE.json")
                    need(j["stages"].get(k+"/audio",{}).get("status")=="FAILED" and k in ALTERNATIVES,"non-repairable stage")
                    f=recovery/k
                    finish_multi(source,anchor,work,row,f,assets,ffmpeg)
                    mode="multi_scene_repair"
            if adopt_only:
                j=load(work/"RC19_STATE.json")
                if j["stages"].get(k+"/render",{}).get("status")!="COMPLETE":
                    f=recovery/k;mode="multi_scene_repair" if (f/"MULTI_REPAIR_QA.json").exists() else "explicit_scene_repair"
            if mode=="multi_scene_repair":
                a=verify_multi(source,anchor,work,k,f)
            elif mode=="explicit_scene_repair":
                a=verified_repair(source,anchor,work,row,f)
            else:
                j=load(work/"RC19_STATE.json")
                for name,h in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(f/name,row[h])
                for stage,file in (("audio","NARRATION_REVIEW_QA.json"),("capture","LIVE_CAPTURE_QA.json"),("render","NEW_"+row["format"].upper()+"_QA.json")):
                    s=j["stages"][k+"/"+stage];need(s["status"]=="COMPLETE","incomplete checkpoint");exact(f/stage/file,s["sha256"])
            result=render_check(f,row,day);fmt=row["format"];v=f/"render"/("NEW_DAILY_"+fmt.upper()+"_REVIEW.mp4");rep=load(f/"render"/("NEW_"+fmt.upper()+"_QA.json"));c=load(f/"capture/LIVE_CAPTURE_QA.json");n=load(f/"audio/NARRATION_REVIEW_QA.json")
            inspect_video(v,rep["resolution"],30,rep["frames"],ffmpeg,True);need(inspect_audio(v,ffmpeg,rep["frames"]*1600)==rep["audio"],"independent audio")
            inspect_video(f/"capture/DAILY_LIVE_CAPTURE.mp4",c["dimensions"],c["fps"],c["frames"],ffmpeg,False)
            exact(f/"audio/captions.srt",n["captions_sha256"])
            dest=out/k;dest.mkdir();shutil.copyfile(v,dest/"video.mp4");shutil.copyfile(f/"audio/captions.srt",dest/"captions.srt")
            exact(dest/"video.mp4",result["video_sha256"]);exact(dest/"captions.srt",n["captions_sha256"])
            items.append({**result,"mode":mode,"slot":row["slot"],"title":row["title"],"video_relative_path":k+"/video.mp4","capture_frames":c["frames"],"max_sample_lag_seconds":c["max_sample_lag_seconds"],"capture_report_sha256":sha(f/"capture/LIVE_CAPTURE_QA.json"),"narration_report_sha256":sha(f/"audio/NARRATION_REVIEW_QA.json"),"captions_sha256":n["captions_sha256"],"repair_report_sha256":sha(f/"MULTI_REPAIR_QA.json") if mode=="multi_scene_repair" else sha(f/"SCENE_REPAIR_QA.json") if mode=="explicit_scene_repair" else None})
            print("VERIFIED",k,flush=True)
        except Exception as e:
            failures.append({"topic":k,"error_type":type(e).__name__});print("HELD",k,type(e).__name__,flush=True)
    for name in ("video_sha256","capture_sha256","narration_sha256"):need(len({x[name] for x in items})==len(items),"duplicate media")
    result={"version":"1.0.0-rc19-phase2","day":day,"selection_sha256":sha(anchor),"source_sha256":sha(Path(__file__)),"items":items,"failures":failures,"verified_frames":sum(x["frames"] for x in items),"capture_frames":sum(x["capture_frames"] for x in items),"complete_daily_batch":len(items)==3 and not failures,"adopt_only":adopt_only,"release_ready_count":0,"live_inventory_complete":False,"youtube_uploads":0,"youtube_schedules":0}
    save(out/"RC19_REVIEW_QA.json",result);print(result,flush=True)
    need(result["complete_daily_batch"],"partial review batch retained")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","anchor","workspace","recovery","out","assets"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--ffmpeg",required=True);p.add_argument("--adopt-only",action="store_true");a=p.parse_args();batch(a.source,a.anchor,a.workspace,a.recovery,a.out,a.assets,a.ffmpeg,a.adopt_only)
