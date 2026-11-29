"""Audit independently accepted headless outputs and the explicit SUM narration revision."""
import argparse,copy,shutil
from pathlib import Path
from production_review_rc6 import sha,exact,need
from run_headless_rc15 import D,selected,render_check,load,capture_check
from run_daily_rc10 import audio_check,spec,save
from replenish_rc14 import steps
from narration_daily_rc9 import normalized
from revise_sum_rc15 import SCRIPT
def check_revision(source,work,original,corrected,row,anchor):
    raw=work/"sum_empty/audio/NARRATION_REVIEW_QA.json";rejected=load(raw)
    need(rejected["all_exact_token_matches"] is False and rejected["spec_sha256"]==row["spec_sha256"],"rejected original")
    v=load(original/"REVISION_QA.json");exact(D/"revise_sum_rc15.py",v["source_sha256"]);exact(raw,v["rejected_narration_sha256"])
    need(v["selection_sha256"]==sha(anchor) and v["original_topic_sha256"]==row["topic_sha256"] and v["original_spec_sha256"]==row["spec_sha256"] and v["release_authorized"] is False,"revision identity")
    t=load(source/"sum_empty/topic.json")
    for s,line in zip(t["scenes"],SCRIPT):s[2]=line
    for file,h in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(original/file,v[h])
    need(load(original/"topic.json")==t and load(original/"narration_spec.json")==spec(t) and load(original/"experiment.json")==row["experiment"]==steps(t),"revision scope")
    before=audio_check(original);after=audio_check(corrected);a=load(corrected/"NUMERIC_REVIEW_QA.json")
    exact(D/"numeric_caption_revision_rc15.py",a["source_sha256"]);exact(original/"REVISION_QA.json",a["source_revision_sha256"]);exact(original/"audio/NARRATION_REVIEW_QA.json",a["source_report_sha256"]);exact(corrected/"audio/ORIGINAL_OBSERVED_NARRATION_QA.json",a["source_report_sha256"]);exact(corrected/"audio/NARRATION_REVIEW_QA.json",a["derived_report_sha256"])
    need(a["pcm_unchanged"] is True and a["raw_asr_unchanged"] is True and a["release_authorized"] is False,"numeric review")
    t["scenes"][1][2]=t["scenes"][1][2].replace("gives thirty.","gives 30.")
    for name,k in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(corrected/name,a[k])
    need(load(corrected/"topic.json")==t and load(corrected/"narration_spec.json")==spec(t) and load(corrected/"experiment.json")==row["experiment"],"numeric scope")
    expected=copy.deepcopy(before)
    need([x["id"] for x in before["scene_timeline"] if not x["exact_token_match"]]==["demonstration"],"unexpected discrepancy")
    for s,x in zip(t["scenes"],expected["scene_timeline"]):
        need(normalized(s[2])==normalized(x["recognized"]),"observed mismatch")
        x["expected"]=s[2];x["exact_token_match"]=True;x["token_similarity"]=1.0
    expected.update({"spec_sha256":a["spec_sha256"],"all_exact_token_matches":True,"review_derivation":"representation_only_thirty_to_30_no_new_audio_or_asr","original_observed_report_sha256":a["source_report_sha256"],"original_spoken_spec_sha256":v["spec_sha256"],"derivation_source_sha256":a["source_sha256"]})
    need(expected==after,"derived report differs")
    for f,k in [("narration.wav","narration_sha256"),("captions.srt","captions_sha256"),("word_captions.json","word_captions_sha256")]:exact(corrected/"audio"/f,before[k]);exact(original/"audio"/f,before[k])
    return a
def audit(source,work,anchor,original,corrected,out,shorts_only=False):
    r,rows=selected(source,anchor);day=r["day"];items=[]
    j=load(work/"RC15_STATE.json");need(j["identity"]=={"day":day,"selection_sha256":sha(anchor),"runner_sha256":sha(D/"run_headless_rc15.py")},"runner journal identity")
    out.mkdir(parents=True,exist_ok=False)
    for row in rows:
        key=row["topic"];f=work/key;mode="runner"
        if key=="sum_empty":
            if shorts_only:continue
            review=check_revision(source,work,original,corrected,row,anchor)
            f=corrected;mode="explicit_numeric_revision"
        else:
            for name in ("topic.json","narration_spec.json","experiment.json"):exact(f/name,sha(source/key/name))
            for stage,file in (("audio","NARRATION_REVIEW_QA.json"),("capture","LIVE_CAPTURE_QA.json"),("render","NEW_SHORT_QA.json")):
                x=j["stages"][key+"/"+stage];need(x["status"]=="COMPLETE","runner stage incomplete");exact(f/stage/file,x["sha256"])
        result=render_check(f,row,day);c=capture_check(f,key)
        receipt=load(f/"render/CAPTURE_RECEIPT.json");need(receipt["fixture_sha256"]==sha(f/"experiment.json"),"fixture receipt")
        fmt=row["format"];v=f/"render"/("NEW_DAILY_"+fmt.upper()+"_REVIEW.mp4")
        dest=out/key;dest.mkdir();shutil.copyfile(v,dest/"video.mp4");exact(dest/"video.mp4",result["video_sha256"])
        items.append({**result,"video_relative_path":(dest/"video.mp4").relative_to(out).as_posix(),"title":row["title"],"mode":mode,"capture_frames":c["frames"],"max_sample_lag_seconds":c["max_sample_lag_seconds"],"capture_report_sha256":sha(f/"capture/LIVE_CAPTURE_QA.json"),"narration_report_sha256":sha(f/"audio/NARRATION_REVIEW_QA.json")})
    for field in ("video_sha256","capture_sha256","narration_sha256"):need(len({x[field] for x in items})==len(items),"duplicate "+field)
    report={"version":"1.0.0-rc15","day":day,"selection_sha256":sha(anchor),"runner_source_sha256":sha(D/"run_headless_rc15.py"),"audit_source_sha256":sha(Path(__file__)),"items":items,"verified_frames":sum(x["frames"] for x in items),"headless_capture_frames":sum(x["capture_frames"] for x in items),"complete_daily_batch":len(items)==3,"automatic_full_batch_verified":False,"release_ready_count":0,"live_inventory_complete":False,"youtube_uploads":0,"youtube_schedules":0}
    if not shorts_only:report["numeric_revision_sha256"]=sha(corrected/"NUMERIC_REVIEW_QA.json")
    save(out/"RC15_REVIEW_QA.json",report);print(report,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","workspace","anchor","original","corrected","out"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--shorts-only",action="store_true");a=p.parse_args();audit(a.source,a.workspace,a.anchor,a.original,a.corrected,a.out,a.shorts_only)
