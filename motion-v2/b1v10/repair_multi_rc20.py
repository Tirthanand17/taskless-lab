"""Bounded multi-scene narration recovery. Original evidence and accepted scenes are immutable."""
import argparse,copy,shutil,subprocess,sys,math
from pathlib import Path
import numpy as np
from production_review_rc6 import sha,exact,need
from narration_daily_rc9 import pcm,wav,energy,normalized,cues,timestamp,validate_words
from repair_scene_rc19 import checked_audio,ALTERNATIVES as ORIGINAL_ALTERNATIVES
ALTERNATIVES=copy.deepcopy(ORIGINAL_ALTERNATIVES)
ALTERNATIVES["sort_numeric_text"].update(cause="Text is compared one character at a time.",takeaway="The original values are still stored as text.")

def check_capture_duration(frames):
    need(type(frames) is int and 60<=math.ceil(frames/5)<=900,"repaired narration outside capture duration; hold for review")
from run_monotonic_rc19 import D,load,selected,capture_with_retry,render_check
from run_daily_rc10 import spec,save,audio_check
from replenish_rc19 import steps

def context(source,anchor,work,key):
    r,rows=selected(source,anchor);row=next(x for x in rows if x["topic"]==key);old=work/key
    for f,h in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(old/f,row[h])
    n=load(old/"audio/NARRATION_REVIEW_QA.json");tracks,words=checked_audio(old/"audio",old/"narration_spec.json",n)
    failed=[i for i,x in enumerate(n["scene_timeline"]) if not x["exact_token_match"] or (i==0 and x["end_frame"]>60)]
    need(1<=len(failed)<=3 and key in ALTERNATIVES,"unsupported repair scope")
    return r,row,old,n,tracks,words,failed

def assembly(t,n,tracks,words,timeline):
    offset=0;allcues=[]
    for k,(x,ws,tr) in enumerate(zip(tracks,words,timeline)):
        delta=(offset-tr["start_frame"]*1600)/48000
        shifted=[{**w,"start":round(w["start"]+delta,6),"end":round(w["end"]+delta,6)} for w in ws]
        need(normalized(" ".join(w["word"] for w in shifted))==normalized(t["scenes"][k][2]),"scene transcription")
        allcues.extend(cues(shifted));tr["start_frame"]=offset//1600;offset+=len(x);tr["end_frame"]=offset//1600
    full=np.concatenate(tracks);validate_words([w for c in allcues for w in c["words"]],offset/48000)
    need(timeline[0]["end_frame"]<=60,"hook length")
    check_capture_duration(len(full)//1600)
    return full,allcues,timeline

def repair(source,anchor,work,key,out,assets,ffmpeg):
    r,row,old,n,tracks,words,failed=context(source,anchor,work,key)
    t=load(old/"topic.json");cfg=spec(t);out.mkdir(parents=True,exist_ok=False);repairs=[];timeline=copy.deepcopy(n["scene_timeline"]);chosen={}
    for i in failed:
        role=t["scenes"][i][0];line=ALTERNATIVES[key][role]
        d=out/("replacement-"+role);d.mkdir();s=copy.deepcopy(cfg);s["scenes"]=[copy.deepcopy(cfg["scenes"][i])];s["scenes"][0]["text"]=line;save(d/"spec.json",s)
        subprocess.run([sys.executable,str(D/"narration_daily_rc9.py"),"--spec",str(d/"spec.json"),"--assets",str(assets),"--ffmpeg",ffmpeg,"--output",str(d/"audio")],cwd=D,check=True,timeout=300)
        q=load(d/"audio/NARRATION_REVIEW_QA.json");a,b=checked_audio(d/"audio",d/"spec.json",q)
        need(q["model_sha256"]==n["model_sha256"] and q["voices_sha256"]==n["voices_sha256"] and q["all_exact_token_matches"] is True and q["asr_screen_pass"] is True and (i!=0 or q["frames_at_30fps"]<=60),"replacement rejected")
        repairs.append({"index":i,"role":role,"text":line,"report_sha256":sha(d/"audio/NARRATION_REVIEW_QA.json")})
        t["scenes"][i][2]=line;tracks[i]=a[0];words[i]=b[0];timeline[i]=copy.deepcopy(q["scene_timeline"][0]);chosen[i]=d/"audio/scene-0.wav"
    need(steps(t)==row["experiment"],"fixture changed")
    save(out/"topic.json",t);save(out/"narration_spec.json",spec(t));shutil.copyfile(old/"experiment.json",out/"experiment.json")
    full,allcues,timeline=assembly(t,n,tracks,words,timeline);dest=out/"audio";dest.mkdir();wav(dest/"narration.wav",full)
    for i,tr in enumerate(timeline):
        shutil.copyfile(chosen.get(i,old/f"audio/scene-{i}.wav"),dest/f"scene-{i}.wav");exact(dest/f"scene-{i}.wav",tr["wav_sha256"])
    save(dest/"word_captions.json",allcues)
    (dest/"captions.srt").write_text("\n\n".join(f"{k}\n{timestamp(c['start'])} --> {timestamp(c['end'])}\n{c['text']}" for k,c in enumerate(allcues,1))+"\n",encoding="utf8")
    report=copy.deepcopy(n);report.update({"samples":len(full),"duration_seconds":len(full)/48000,"frames_at_30fps":len(full)//1600,"narration_sha256":sha(dest/"narration.wav"),"captions_sha256":sha(dest/"captions.srt"),"word_captions_sha256":sha(dest/"word_captions.json"),"spec_sha256":sha(out/"narration_spec.json"),"scene_timeline":timeline,"caption_cues":len(allcues),"recognized_words":sum(x["word_count"] for x in timeline),"all_exact_token_matches":True,"asr_screen_pass":True,"energy":energy(full),"review_derivation":"actual_multi_scene_regeneration_observed_words_rebased","original_report_sha256":sha(old/"audio/NARRATION_REVIEW_QA.json"),"replacement_report_sha256s":[x["report_sha256"] for x in repairs],"derivation_source_sha256":sha(Path(__file__))})
    save(dest/"NARRATION_REVIEW_QA.json",report);audio_check(out);checked_audio(dest,out/"narration_spec.json",report)
    receipt={"schema":"FLOWMINUTE_RC20_MULTI_SCENE_REPAIR_V1","day":r["day"],"topic":key,"source_sha256":sha(Path(__file__)),"selection_sha256":sha(anchor),"original_report_sha256":report["original_report_sha256"],"topic_sha256":sha(out/"topic.json"),"spec_sha256":sha(out/"narration_spec.json"),"derived_report_sha256":sha(dest/"NARRATION_REVIEW_QA.json"),"repairs":repairs,"preserved_scene_hashes":[x["wav_sha256"] for i,x in enumerate(n["scene_timeline"]) if i not in failed],"release_authorized":False}
    save(out/"MULTI_REPAIR_QA.json",receipt);verify(source,anchor,work,key,out);return receipt

def verify(source,anchor,work,key,out):
    r,row,old,n,tracks,words,failed=context(source,anchor,work,key);a=load(out/"MULTI_REPAIR_QA.json")
    need(a["schema"]=="FLOWMINUTE_RC20_MULTI_SCENE_REPAIR_V1" and a["day"]==r["day"] and a["topic"]==key and a["selection_sha256"]==sha(anchor) and a["source_sha256"]==sha(Path(__file__)) and a["release_authorized"] is False,"repair scope")
    exact(old/"audio/NARRATION_REVIEW_QA.json",a["original_report_sha256"]);exact(out/"topic.json",a["topic_sha256"]);exact(out/"narration_spec.json",a["spec_sha256"]);exact(out/"audio/NARRATION_REVIEW_QA.json",a["derived_report_sha256"])
    t=load(old/"topic.json");cfg=spec(t);timeline=copy.deepcopy(n["scene_timeline"])
    need([x["index"] for x in a["repairs"]]==failed,"repair roles")
    for x in a["repairs"]:
        i=x["index"];role=t["scenes"][i][0];line=ALTERNATIVES[key][role];need(x["role"]==role and x["text"]==line,"replacement script")
        d=out/("replacement-"+role);exact(d/"audio/NARRATION_REVIEW_QA.json",x["report_sha256"]);q=load(d/"audio/NARRATION_REVIEW_QA.json");aa,bb=checked_audio(d/"audio",d/"spec.json",q)
        s=copy.deepcopy(cfg);s["scenes"]=[copy.deepcopy(cfg["scenes"][i])];s["scenes"][0]["text"]=line
        need(load(d/"spec.json")==s and q["model_sha256"]==n["model_sha256"] and q["voices_sha256"]==n["voices_sha256"] and q["all_exact_token_matches"] is True and q["asr_screen_pass"] is True,"replacement observation")
        t["scenes"][i][2]=line;tracks[i]=aa[0];words[i]=bb[0];timeline[i]=copy.deepcopy(q["scene_timeline"][0])
    full,allcues,timeline=assembly(t,n,tracks,words,timeline);der=audio_check(out);newtracks,newwords=checked_audio(out/"audio",out/"narration_spec.json",der)
    need(load(out/"topic.json")==t and load(out/"narration_spec.json")==spec(t) and load(out/"experiment.json")==row["experiment"]==steps(t),"fixture or script changed")
    need(np.array_equal(full,pcm(out/"audio/narration.wav")) and timeline==der["scene_timeline"] and allcues==load(out/"audio/word_captions.json"),"derived PCM or timeline changed")
    need(der["original_report_sha256"]==a["original_report_sha256"] and der["replacement_report_sha256s"]==[x["report_sha256"] for x in a["repairs"]] and der["derivation_source_sha256"]==a["source_sha256"] and der["all_exact_token_matches"] is True and der["release_authorized"] is False,"derived report")
    need(a["preserved_scene_hashes"]==[x["wav_sha256"] for i,x in enumerate(n["scene_timeline"]) if i not in failed],"preserved scene hashes")
    return a

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","anchor","workspace","out","assets"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--topic",required=True);p.add_argument("--ffmpeg",required=True);p.add_argument("--audio-only",action="store_true");a=p.parse_args()
    repair(a.source,a.anchor,a.workspace,a.topic,a.out,a.assets,a.ffmpeg)
    if not a.audio_only:
        capture_with_retry(a.out,a.topic)
        r,rows=selected(a.source,a.anchor);row=next(x for x in rows if x["topic"]==a.topic)
        subprocess.run([sys.executable,str(D/"render_monotonic_rc19.py"),"--topic",a.topic,"--day",r["day"],"--folder",str(a.out),"--capture",str(a.out/"capture"),"--out",str(a.out/"render"),"--ffmpeg",a.ffmpeg],cwd=D,check=True,timeout=900)
        save(a.out/"REPAIRED_VIDEO_QA.json",render_check(a.out,row,r["day"]))
