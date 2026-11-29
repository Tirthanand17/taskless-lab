"""Representation-only correction: thirty -> 30, preserving raw observed audio/ASR."""
import argparse,copy,shutil
from pathlib import Path
from production_review_rc6 import sha,exact,need
from run_headless_rc15 import D,load
from run_daily_rc10 import spec,save,audio_check
from narration_daily_rc9 import normalized
from revise_sum_rc15 import SCRIPT
def prepare(source,out):
    rev=load(source/"REVISION_QA.json");need(rev["release_authorized"] is False and rev["topic"]=="sum_empty","revision scope")
    exact(D/"revise_sum_rc15.py",rev["source_sha256"]);exact(D/"RC14_REPLENISHMENT_QA.json",rev["selection_sha256"])
    for name,k in [("topic.json","topic_sha256"),("narration_spec.json","spec_sha256"),("experiment.json","experiment_sha256")]:exact(source/name,rev[k])
    original=audio_check(source);need(original["all_exact_token_matches"] is False and original["scene_timeline"][0]["end_frame"]<=60,"source gate")
    t=load(source/"topic.json");need([s[2] for s in t["scenes"]]==SCRIPT,"scene source")
    revised=copy.deepcopy(t);revised["scenes"][1][2]=revised["scenes"][1][2].replace("gives thirty.","gives 30.")
    need(revised["scenes"][1][2]!=t["scenes"][1][2],"missing numeral")
    n=copy.deepcopy(original)
    need([s["id"] for s in n["scene_timeline"] if not s["exact_token_match"]]==["demonstration"],"unexpected transcript discrepancy")
    for scene,row in zip(revised["scenes"],n["scene_timeline"]):
        need(normalized(scene[2])==normalized(row["recognized"]),"non-numeric mismatch")
        row["expected"]=scene[2];row["exact_token_match"]=True;row["token_similarity"]=1.0
    out.mkdir(parents=True,exist_ok=False);save(out/"topic.json",revised);save(out/"narration_spec.json",spec(revised));shutil.copyfile(source/"experiment.json",out/"experiment.json")
    shutil.copytree(source/"audio",out/"audio")
    shutil.copyfile(source/"audio/NARRATION_REVIEW_QA.json",out/"audio/ORIGINAL_OBSERVED_NARRATION_QA.json")
    n.update({"spec_sha256":sha(out/"narration_spec.json"),"all_exact_token_matches":True,"review_derivation":"representation_only_thirty_to_30_no_new_audio_or_asr","original_observed_report_sha256":sha(source/"audio/NARRATION_REVIEW_QA.json"),"original_spoken_spec_sha256":rev["spec_sha256"],"derivation_source_sha256":sha(Path(__file__))})
    save(out/"audio/NARRATION_REVIEW_QA.json",n)
    for file,key in [("narration.wav","narration_sha256"),("captions.srt","captions_sha256"),("word_captions.json","word_captions_sha256")]:exact(out/"audio"/file,original[key])
    audio_check(out)
    save(out/"NUMERIC_REVIEW_QA.json",{"schema":"FLOWMINUTE_RC15_NUMERIC_REPRESENTATION_V1","source_revision_sha256":sha(source/"REVISION_QA.json"),"source_report_sha256":sha(source/"audio/NARRATION_REVIEW_QA.json"),"source_sha256":sha(Path(__file__)),"derived_report_sha256":sha(out/"audio/NARRATION_REVIEW_QA.json"),"topic_sha256":sha(out/"topic.json"),"spec_sha256":sha(out/"narration_spec.json"),"experiment_sha256":sha(out/"experiment.json"),"pcm_unchanged":True,"raw_asr_unchanged":True,"correction":"thirty -> 30; only written numeral representation","release_authorized":False})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();prepare(a.source,a.out)
