"""Explicit bounded scene-only recovery using real fresh synthesis and ASR.
Retain original PCM and words of all accepted scenes. Never alters rejected evidence.
"""
import argparse,copy,shutil,subprocess,sys
from pathlib import Path
import numpy as np
from production_review_rc6 import sha,exact,need
from narration_daily_rc9 import pcm,wav,energy,normalized,cues,timestamp,validate_words
from run_monotonic_rc19 import D,load,selected,capture_with_retry,render_check
from run_daily_rc10 import spec,save,audio_check
from replenish_rc19 import steps
from replenish_rc19 import BANK,ROLES
ALTERNATIVES={t["id"]:dict(zip(ROLES,t["alternatives"])) for t in load(D/BANK)}
def alternative_for(key,report):
    failed=[x["id"] for x in report["scene_timeline"] if not x["exact_token_match"]]
    need(len(failed)==1 and key in ALTERNATIVES and failed[0] in ALTERNATIVES[key],"unsupported repair scope")
    return failed[0],[ALTERNATIVES[key][failed[0]]]
def checked_audio(a,s,n):
    for name,k in [("narration.wav","narration_sha256"),("captions.srt","captions_sha256"),("word_captions.json","word_captions_sha256")]:exact(a/name,n[k])
    exact(s,n["spec_sha256"]);exact(D/"narration_daily_rc9.py",n["script_sha256"])
    need(n["voice"]=="af_heart" and n["synthetic"] is True and n["release_authorized"] is False and n["human_listening_approved"] is False,"audio scope")
    full=pcm(a/"narration.wav");tracks=[];pos=0;allwords=[w for c in load(a/"word_captions.json") for w in c["words"]]
    validate_words(allwords,n["duration_seconds"]);groups=[]
    for i,r in enumerate(n["scene_timeline"]):
        exact(a/f"scene-{i}.wav",r["wav_sha256"]);x=pcm(a/f"scene-{i}.wav")
        need(r["start_frame"]*1600==pos and r["end_frame"]*1600==pos+len(x) and np.array_equal(full[pos:pos+len(x)],x),"scene PCM")
        ws=[w for w in allwords if r["start_frame"]/30-.000001<=w["start"]<r["end_frame"]/30-.000001]
        need(ws and normalized(" ".join(w["word"] for w in ws))==normalized(r["recognized"]) and all(w["end"]<=r["end_frame"]/30+.000001 for w in ws),"scene observed words")
        groups.append(ws);tracks.append(x);pos+=len(x)
    need(pos==len(full)==n["samples"] and sum(map(len,groups))==len(allwords),"audio timeline")
    return tracks,groups
def repair(source,anchor,work,key,out,assets,ffmpeg,produce=True):
    r,rows=selected(source,anchor);row=next(x for x in rows if x["topic"]==key);old=work/key
    need(key in ALTERNATIVES,"unregistered recovery")
    role,options=alternative_for(key,load(old/"audio/NARRATION_REVIEW_QA.json"))
    for f,h in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(old/f,row[h])
    n=load(old/"audio/NARRATION_REVIEW_QA.json");tracks,words=checked_audio(old/"audio",old/"narration_spec.json",n)
    need([x["id"] for x in n["scene_timeline"] if not x["exact_token_match"]]==[role] and n["all_exact_token_matches"] is False,"unexpected ASR failure scope")
    t=load(old/"topic.json");i=next(i for i,x in enumerate(t["scenes"]) if x[0]==role);cfg=spec(t)
    out.mkdir(parents=True,exist_ok=False);attempts=[]
    for j,line in enumerate(options,1):
        d=out/f"attempt-{j}";d.mkdir();s=copy.deepcopy(cfg);s["scenes"]=[copy.deepcopy(cfg["scenes"][i])];s["scenes"][0]["text"]=line
        save(d/"spec.json",s)
        subprocess.run([sys.executable,str(D/"narration_daily_rc9.py"),"--spec",str(d/"spec.json"),"--assets",str(assets),"--ffmpeg",ffmpeg,"--output",str(d/"audio")],cwd=D,check=True,timeout=300)
        q=load(d/"audio/NARRATION_REVIEW_QA.json");a,b=checked_audio(d/"audio",d/"spec.json",q)
        need(q["model_sha256"]==n["model_sha256"] and q["voices_sha256"]==n["voices_sha256"],"voice identity")
        passed=q["all_exact_token_matches"] is True and q["asr_screen_pass"] is True and (role!="hook" or q["frames_at_30fps"]<=60)
        attempts.append({"attempt":j,"text":line,"report_sha256":sha(d/"audio/NARRATION_REVIEW_QA.json"),"accepted":passed})
        if passed:break
    else:raise ValueError("all scene alternatives rejected")
    t["scenes"][i][2]=line;need(steps(t)==row["experiment"],"fixture changed")
    save(out/"topic.json",t);save(out/"narration_spec.json",spec(t));shutil.copyfile(old/"experiment.json",out/"experiment.json")
    dest=out/"audio";dest.mkdir();tracks[i]=a[0];words[i]=b[0]
    timeline=copy.deepcopy(n["scene_timeline"]);timeline[i]=copy.deepcopy(q["scene_timeline"][0]);offset=0;allcues=[]
    for k,(x,ws,tr) in enumerate(zip(tracks,words,timeline)):
        oldstart=tr["start_frame"]/30;delta=offset/48000-oldstart
        shifted=[{**w,"start":round(w["start"]+delta,6),"end":round(w["end"]+delta,6)} for w in ws]
        need(normalized(" ".join(w["word"] for w in shifted))==normalized(t["scenes"][k][2]),"scene transcription")
        allcues.extend(cues(shifted));tr["start_frame"]=offset//1600;offset+=len(x);tr["end_frame"]=offset//1600
        src=(d/"audio/scene-0.wav" if k==i else old/f"audio/scene-{k}.wav");shutil.copyfile(src,dest/f"scene-{k}.wav");exact(dest/f"scene-{k}.wav",tr["wav_sha256"])
    full=np.concatenate(tracks);wav(dest/"narration.wav",full)
    validate_words([w for c in allcues for w in c["words"]],offset/48000)
    save(dest/"word_captions.json",allcues)
    (dest/"captions.srt").write_text("\n\n".join(f"{k}\n{timestamp(c['start'])} --> {timestamp(c['end'])}\n{c['text']}" for k,c in enumerate(allcues,1))+"\n",encoding="utf8")
    qreport=copy.deepcopy(n);qreport.update({"samples":offset,"duration_seconds":offset/48000,"frames_at_30fps":offset//1600,"narration_sha256":sha(dest/"narration.wav"),"captions_sha256":sha(dest/"captions.srt"),"word_captions_sha256":sha(dest/"word_captions.json"),"spec_sha256":sha(out/"narration_spec.json"),"scene_timeline":timeline,"caption_cues":len(allcues),"recognized_words":sum(x["word_count"] for x in timeline),"all_exact_token_matches":True,"asr_screen_pass":True,"energy":energy(full),"review_derivation":"actual_single_scene_regeneration_with_original_observed_words_rebased","original_report_sha256":sha(old/"audio/NARRATION_REVIEW_QA.json"),"replacement_report_sha256":sha(d/"audio/NARRATION_REVIEW_QA.json"),"derivation_source_sha256":sha(Path(__file__))})
    save(dest/"NARRATION_REVIEW_QA.json",qreport)
    audio_check(out);checked_audio(dest,out/"narration_spec.json",qreport)
    save(out/"SCENE_REPAIR_QA.json",{"schema":"FLOWMINUTE_RC19_SCENE_REPAIR_V1","day":r["day"],"topic":key,"role":role,"source_sha256":sha(Path(__file__)),"selection_sha256":sha(anchor),"original_report_sha256":qreport["original_report_sha256"],"original_topic_sha256":row["topic_sha256"],"topic_sha256":sha(out/"topic.json"),"spec_sha256":sha(out/"narration_spec.json"),"derived_report_sha256":sha(dest/"NARRATION_REVIEW_QA.json"),"attempts":attempts,"preserved_scene_hashes":[x["wav_sha256"] for k,x in enumerate(n["scene_timeline"]) if k!=i],"release_authorized":False})
    print("VERIFIED repaired audio",key,offset//1600,flush=True)
    if produce:
        capture_with_retry(out,key)
        subprocess.run([sys.executable,str(D/"render_monotonic_rc19.py"),"--topic",key,"--day",r["day"],"--folder",str(out),"--capture",str(out/"capture"),"--out",str(out/"render"),"--ffmpeg",ffmpeg],cwd=D,check=True,timeout=900)
        result=render_check(out,row,r["day"]);save(out/"REPAIRED_VIDEO_QA.json",result);print("VERIFIED repaired video",key,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","anchor","workspace","out","assets"):p.add_argument("--"+k,required=True,type=Path)
    p.add_argument("--topic",required=True,choices=list(ALTERNATIVES));p.add_argument("--ffmpeg",required=True);p.add_argument("--audio-only",action="store_true");a=p.parse_args();repair(a.source,a.anchor,a.workspace,a.topic,a.out,a.assets,a.ffmpeg,not a.audio_only)
