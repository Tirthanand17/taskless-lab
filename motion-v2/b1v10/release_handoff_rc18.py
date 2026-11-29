"""Create review packages from the already accepted RC16/17 exact batches.
No signing, uploads, credentials or scheduler changes.
"""
import argparse,datetime as dt,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from production_review_rc6 import sha,exact,need,inspect_video,inspect_audio
from run_daily_rc10 import save
from select_topics_rc12 import D,load
from release_handoff_rc14 import cues
from autopilot.core import CHANNEL_ID
from autopilot.daily_cloud_plan import PUBLISH_SLOTS
from autopilot.branch1_ops_inventory_rc18 import TOPICS
from scripts.publish_youtube import REQUIRED_APPROVALS,approval_allows_exact_video
from scripts.validate_release import validate
ROOT=D.parents[1]
BATCHES={"2026-12-02":("RC16_BATCH_QA.json","RC16_REVIEW_QA.json","RC14_REPLENISHMENT_QA.json"),"2026-12-03":("RC17_BATCH_QA.json","RC17_REVIEW_QA.json","RC17_SELECTION_QA.json")}
COPY={
"zip_mismatch":("Python zip: Where Did the Last Item Go?","Default zip stops at the shortest input. Strict mode detects unequal lengths when the iterator is consumed.","PYTHON ZIP","3 + 2","Only 2 pairs"),
"sum_empty":("SQL SUM: Why Your Total Is NULL","An empty result can produce NULL instead of zero. Compare SUM, COALESCE and SQLite TOTAL on the same local table.","SQL SUM","NULL vs 0","Choose deliberately"),
"dict_none":("Python dict.get: Missing or None?","A stored None and a missing key can look identical with get. Check membership when existence matters.","PYTHON DICT","None / None","Same value, different state"),
"all_empty":("Python all(): Why an Empty List Passes","The all function returns true for an empty iterable. Require input separately when an empty collection should fail validation.","PYTHON ALL","[] = TRUE","Check for input"),
"left_join_filter":("SQL LEFT JOIN: Where Did the Customer Go?","A right-table filter in WHERE can remove unmatched rows. Move the condition into ON when every left-table row must be preserved.","SQL LEFT JOIN","A  /  A B","WHERE vs ON"),
"list_shared_rows":("Python Lists: Why Did Both Rows Change?","Repeating a nested list repeats references to the same object. A comprehension can create independent inner lists.","PYTHON LISTS","9 9  /  9 0","Shared vs separate")
}
def thumbnail(key,path):
    _,_,label,result,note=COPY[key]
    im=Image.new("RGB",(1280,720),"#09131F");d=ImageDraw.Draw(im)
    def f(n):return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",n)
    d.rounded_rectangle((42,42,1238,678),26,fill="#132536",outline="#45627A",width=3)
    d.text((84,82),"FLOWMINUTE LAB / REAL SOFTWARE",font=f(30),fill="#72E3ED")
    d.text((84,165),label,font=f(66),fill="#F3F7FC")
    size=150
    while d.textlength(result,font=f(size))>1070:size-=5
    d.text((640,365),result,font=f(size),fill="#D1FA83",anchor="mm")
    d.line((84,503,1196,503),fill="#45627A",width=3)
    d.text((84,552),note,font=f(50),fill="#F3F7FC")
    im.save(path,quality=95,subsampling=0);need(path.stat().st_size<2000000,"thumbnail bytes")
def prepare(day,review,out,ffmpeg):
    name,local,selection=BATCHES[day];exact(review/local,sha(D/name));b=load(D/name);s=load(D/selection)
    need(b["complete_daily_batch"] is True and b["release_ready_count"]==0 and b["day"]==s["day"]==day and b["selection_sha256"]==sha(D/selection),"batch scope")
    need(len(b["items"])==3 and len({x["video_sha256"] for x in b["items"]})==3,"batch count")
    out.mkdir(parents=True,exist_ok=False);items=[];privacy=load(ROOT/"config/privacy.json")
    for row,t,slot in zip(b["items"],s["selected"],PUBLISH_SLOTS):
        key=row["topic"];fmt=row["format"];need(row["release_authorized"] is False and key==t["topic"] and row["slot"]==slot[0] and fmt==slot[1] and row["episode_id"] in TOPICS,"candidate scope")
        video=review/key/"video.mp4";srt=review/key/"captions.srt";exact(video,row["video_sha256"]);exact(srt,row["captions_sha256"])
        inspect_video(video,[1080,1920] if fmt=="short" else [1920,1080],30,row["frames"],ffmpeg,True)
        audio=inspect_audio(video,ffmpeg,row["frames"]*1600)
        dest=out/key;dest.mkdir();shutil.copyfile(video,dest/"video.mp4");shutil.copyfile(srt,dest/"captions.srt")
        caption=cues(dest/"captions.srt",row["duration_seconds"]);title,desc,*_=COPY[key]
        tags=["python","coding tips","software tutorial"] if fmt=="short" else ["sql","sqlite","data analysis","software tutorial"]
        title+= " #Shorts" if fmt=="short" else ""
        meta={"id":row["episode_id"],"title":title,"description":desc+"\n\nOfficial reference: "+t["source_url"]+"\n\nOriginal local software demonstration with synthetic narration.\n\n"+("#Python #Coding #Shorts" if fmt=="short" else "#SQL #SQLite #DataAnalysis"),"tags":tags,"language":"en","duration_seconds":row["duration_seconds"],"captions":caption}
        need(not validate(meta,privacy.get("blocked_literals",[])),"metadata gate")
        save(dest/"episode.json",meta);thumbnail(key,dest/"thumbnail.jpg")
        hashes={n:sha(dest/n) for n in ("video.mp4","captions.srt","thumbnail.jpg","episode.json")}
        need(hashes["video.mp4"]==row["video_sha256"] and hashes["captions.srt"]==row["captions_sha256"],"copy bytes")
        approval={"approved_video_sha256":hashes["video.mp4"],**{k:False for k in REQUIRED_APPROVALS},"owner_publish_authorized":False,"release_status":"NOT_APPROVED_REVIEW_ONLY"}
        save(dest/"approval_template.json",approval);need(not approval_allows_exact_video(approval,hashes["video.mp4"]),"unsigned release")
        date=dt.datetime.fromisoformat(day+"T"+slot[2]+":00+05:30").astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        items.append({"episode_id":row["episode_id"],"topic":key,"title":title,"format":fmt,"proposed_publish_at_utc":date,"files":hashes,"caption_cues":len(caption),"audio":audio,"approval_template_sha256":sha(dest/"approval_template.json"),"release_authorized":False})
    r={"schema":"FLOWMINUTE_RC18_REVIEW_HANDOFF_V1","day":day,"channel_id":CHANNEL_ID,"source_batch_sha256":sha(D/name),"source_sha256":sha(Path(__file__)),"items":items,"release_ready_count":0,"owner_inventory_complete":False,"protected_main_artifact_available":False,"youtube_uploads":0,"youtube_schedules":0}
    save(out/"HANDOFF_QA.json",r);print("VERIFIED handoff",day,len(items),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--day",required=True,choices=list(BATCHES));p.add_argument("--review",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--ffmpeg",required=True);a=p.parse_args();prepare(a.day,a.review,a.out,a.ffmpeg)
