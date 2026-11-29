"""Correct all() cover wording without mutating the previous handoff."""
import argparse,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from production_review_rc6 import sha,exact,need,D
from run_daily_rc10 import save
from select_topics_rc12 import load
from scripts.publish_youtube import approval_allows_exact_video
def revise(source,out):
    prior=D/"RC18_DEC03_HANDOFF_QA.json"
    exact(source/"HANDOFF_QA.json",sha(prior))
    report=load(prior);row=next(x for x in report["items"] if x["topic"]=="all_empty")
    need(row["release_authorized"] is False and report["release_ready_count"]==0,"review scope")
    old=source/"all_empty"
    for n,h in row["files"].items():exact(old/n,h)
    exact(old/"approval_template.json",row["approval_template_sha256"])
    out.mkdir(parents=True,exist_ok=False)
    for n in ("video.mp4","captions.srt","episode.json","approval_template.json"):
        shutil.copyfile(old/n,out/n);exact(out/n,sha(old/n))
    im=Image.new("RGB",(1280,720),"#09131F");d=ImageDraw.Draw(im)
    def f(n):return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",n)
    d.rounded_rectangle((42,42,1238,678),26,fill="#132536",outline="#45627A",width=3)
    d.text((84,82),"FLOWMINUTE LAB / REAL SOFTWARE",font=f(30),fill="#72E3ED")
    d.text((84,165),"PYTHON ALL()",font=f(66),fill="#F3F7FC")
    d.text((640,365),"all([]) = True",font=f(132),fill="#D1FA83",anchor="mm")
    d.line((84,503,1196,503),fill="#45627A",width=3)
    d.text((84,552),"Require input when needed",font=f(50),fill="#F3F7FC")
    im.save(out/"thumbnail.jpg",quality=95,subsampling=0)
    need((out/"thumbnail.jpg").stat().st_size<2000000,"thumbnail size")
    approval=load(out/"approval_template.json");need(not approval_allows_exact_video(approval,sha(out/"video.mp4")),"unsigned review")
    r={"schema":"FLOWMINUTE_RC19_COVER_REVISION_V1","source_sha256":sha(Path(__file__)),"prior_handoff_sha256":sha(prior),"episode_id":row["episode_id"],"old_thumbnail_sha256":row["files"]["thumbnail.jpg"],"files":{n:sha(out/n) for n in ("video.mp4","captions.srt","episode.json","thumbnail.jpg")},"approval_template_sha256":sha(out/"approval_template.json"),"release_authorized":False,"youtube_uploads":0,"youtube_schedules":0}
    need(r["files"]["thumbnail.jpg"]!=r["old_thumbnail_sha256"],"cover unchanged")
    save(out/"COVER_REVISION_QA.json",r);print("Verified revised cover")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();revise(a.source,a.out)
