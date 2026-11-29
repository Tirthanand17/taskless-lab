"""Prepare exact owner-review handoff for the verified December 1 batch.
No credentials, signature generation, uploads or scheduler access.
"""
import argparse,datetime as dt,json,re,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from production_review_rc6 import sha,exact,need
from run_direct_rc13 import check_topic,check_render,adopt_union
from run_generic_rc12 import selection
from run_daily_rc10 import audio_check,save
from select_topics_rc12 import D,load
from autopilot.core import CHANNEL_ID
from autopilot.branch1_age_matched_learning import read_csv,summary
from scripts.publish_youtube import REQUIRED_APPROVALS,approval_allows_exact_video
from scripts.validate_release import validate
ROOT=D.parents[1]
COPY={
"counter_difference":("Where did the negative count go?","The Counter subtraction operator discards nonpositive counts. The subtract method retains negative counts. We run both operations on the same invented values and compare their actual results.","COUNTER","{}  vs  -3","NEGATIVE COUNT",["python","collections Counter","python programming","coding tips"]),
"union_duplicates":("SQL UNION vs UNION ALL: The Missing Row","UNION removes duplicate result rows; UNION ALL keeps them. Our local SQLite example returns three distinct rows versus four retained rows. Use the operation that matches the meaning of the data.","SQL UNION","3 vs 4","ROWS RETURNED",["sql","sqlite","union all","sql tutorial","data analysis"]),
"partition_text":("Python split vs partition: Keep the Rest","Python partition separates at the first matching separator and returns three parts. Compare split and partition using the same local example.","PYTHON STRINGS","a : b:c","SPLIT ONCE",["python","string partition","python split","coding tips"])}
def seconds(s):
    m=re.fullmatch(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})",s);need(m is not None,"SRT timing")
    a,b,c,d=map(int,m.groups());need(b<60 and c<60,"SRT clock");return a*3600+b*60+c+d/1000
def cues(path,duration):
    out=[];prev=-1
    for i,block in enumerate(re.split(r"\n\s*\n",path.read_text(encoding="utf-8-sig").strip()),1):
        lines=block.splitlines();need(len(lines)>=3 and lines[0]==str(i),"SRT sequence")
        a,b=map(seconds,lines[1].split(" --> "));need(prev<=a<b<=duration+.002,"SRT bounds")
        text=" ".join(lines[2:]).strip();need(bool(text),"empty caption");out.append({"start":a,"end":b,"text":text});prev=b
    need(bool(out),"no captions");return out
def thumbnail(key,path):
    _,_,label,result,sub,_=COPY[key]
    im=Image.new("RGB",(1280,720),"#09131F");d=ImageDraw.Draw(im)
    def font(n,bold=True):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if bold else "segoeui.ttf"),n)
    d.rounded_rectangle((42,42,1238,678),26,fill="#132536",outline="#45627A",width=3)
    d.text((84,82),"FLOWMINUTE LAB  /  REAL SOFTWARE",font=font(30),fill="#72E3ED")
    d.text((84,165),label,font=font(66),fill="#F3F7FC")
    size=155
    while d.textlength(result,font=font(size))>1070:size-=5
    d.text((640,365),result,font=font(size),fill="#D1FA83",anchor="mm")
    d.line((84,503,1196,503),fill="#45627A",width=3)
    d.text((84,552),sub,font=font(54),fill="#F3F7FC")
    im.save(path,quality=95,subsampling=0);need(path.stat().st_size<2_000_000,"thumbnail size")
def prepare(source,work,union,out):
    source=source.absolute();work=work.absolute();union=union.absolute();out=out.absolute()
    batch=load(work/"RC13_BATCH_QA.json");exact(work/"RC13_BATCH_QA.json",sha(D/"RC13_DEC01_BATCH_QA.json"))
    rows=selection(source,"2026-12-01");out.mkdir(parents=True,exist_ok=False);items=[]
    privacy=load(ROOT/"config/privacy.json")
    for row,entry in zip(rows,batch["slots"]):
        key=row["topic"];need(key==entry["topic"],"batch topic")
        if key=="union_duplicates":
            # Recheck existing adopted copy without mutating original assets.
            exact(union/"RC13_UNION_GDI_AUDIT_QA.json",sha(D/"RC13_UNION_GDI_AUDIT_QA.json"))
            a=load(union/"RC13_UNION_GDI_AUDIT_QA.json");need(a["video_sha256"]==entry["video_sha256"] and a["render_report_sha256"]==entry["report_sha256"] and a["release_authorized"] is False,"union audit")
            folder=union
        else:
            folder=work/key;check_topic(source,work,row);v=check_render(folder,row);need(all(entry[k]==v[k] for k in v),"batch mismatch")
        n=audio_check(folder);srt=folder/"audio/captions.srt";exact(srt,n["captions_sha256"])
        video=work/entry["video_relative_path"];exact(video,entry["video_sha256"])
        dest=out/key;dest.mkdir();shutil.copyfile(video,dest/"video.mp4");shutil.copyfile(srt,dest/"captions.srt")
        caption=cues(dest/"captions.srt",entry["duration_seconds"])
        title,desc,_,_,_,tags=COPY[key]
        if row["format"]=="short":title+=" #Shorts"
        hashtags="#Python #Coding #Programming #Shorts" if row["format"]=="short" else "#SQL #SQLite #DataAnalysis"
        episode="fm_20261201_"+key+"_"+row["format"]
        meta={"id":episode,"title":title,"description":desc+"\n\nOfficial reference: "+row["source_url"]+"\n\nOriginal local software demonstration with synthetic narration.\n\n"+hashtags,"tags":tags,"language":"en","duration_seconds":entry["duration_seconds"],"captions":caption}
        need(not validate(meta,privacy.get("blocked_literals",[])),"metadata validation")
        save(dest/"episode.json",meta);thumbnail(key,dest/"thumbnail.jpg")
        hashes={name:sha(dest/name) for name in ("video.mp4","captions.srt","thumbnail.jpg","episode.json")}
        need(hashes["video.mp4"]==entry["video_sha256"] and hashes["captions.srt"]==n["captions_sha256"],"copied bytes")
        approval={"approved_video_sha256":hashes["video.mp4"],**{k:False for k in REQUIRED_APPROVALS},"owner_publish_authorized":False,"release_status":"NOT_APPROVED_REVIEW_ONLY"}
        save(dest/"approval_template.json",approval);need(not approval_allows_exact_video(approval,hashes["video.mp4"]),"unsigned")
        date=dt.datetime.fromisoformat("2026-12-01T"+entry["reference_local_time"]+":00+05:30").astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        items.append({"episode_id":episode,"topic":key,"format":row["format"],"title":title,"proposed_publish_at_utc":date,"files":hashes,"caption_cues":len(caption),"approval_template_sha256":sha(dest/"approval_template.json"),"release_authorized":False})
    report={"schema":"FLOWMINUTE_RC14_REVIEW_HANDOFF_V1","channel_id":CHANNEL_ID,"source_batch_sha256":sha(work/"RC13_BATCH_QA.json"),"source_sha256":sha(Path(__file__)),"items":items,"release_ready_count":0,"owner_inventory_complete":False,"protected_main_artifact_available":False,"youtube_uploads":0,"youtube_schedules":0}
    save(out/"HANDOFF_QA.json",report);print(json.dumps(report,indent=2))
def feedback(csv,out):
    if csv is None:
        result={"status":"WAITING_FOR_AGE_MATCHED_OWNER_STUDIO_CSV","source_kind":None,"recommendations":[],"change_cadence":False,"audience_recovery_proven":False}
    else:
        data=summary(read_csv(csv));recommendations=[]
        for x in data["comparisons"]:
            delta=x["pilot_minus_baseline_percentage_points"]
            if delta is None:continue
            if delta<0:
                action="Review first frame and hook" if x["format"]=="short" else "Review first 30 seconds and promise delivery"
            else:action="Retain as a test hypothesis; collect another age-matched sample"
            recommendations.append({"format":x["format"],"series":x["series"],"age_hours":x["age_target_hours"],"delta_pp":delta,"action":action})
        result={"status":"DESCRIPTIVE_OWNER_CURATED_INPUT_ONLY","source_kind":"owner_curated_csv_not_independently_authenticated","input_sha256":sha(csv),"analytics":data,"recommendations":recommendations,"change_cadence":False,"audience_recovery_proven":False}
    need(not out.exists(),"output exists");save(out,result)
if __name__=="__main__":
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd",required=True);a=sub.add_parser("prepare")
    for k in ("source","workspace","union","out"):a.add_argument("--"+k,type=Path,required=True)
    a=sub.add_parser("feedback");a.add_argument("--csv",type=Path);a.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if a.cmd=="prepare":prepare(a.source,a.workspace,a.union,a.out)
    else:feedback(a.csv,a.out)
