"""RC13 evidence-timed animated result panels for the three RC12 review videos.

No new footage or audio claimed. No publishing. The original result cards are
replaced; the recorded terminal, captions and soundtrack are preserved.
"""
import argparse,functools,json,subprocess,tempfile
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from production_review_rc6 import need,sha,exact,inspect_video,inspect_audio
from narration_review import pcm
from run_generic_rc12 import selection,render_check
from scripts.publish_youtube import approval_allows_exact_video
D=Path(__file__).resolve().parent
BG="#132536";EDGE="#45627A";INK="#F3F7FC";MUTED="#B7CBDD";CYAN="#72E3ED";LIME="#D1FA83";ORANGE="#FFB29E"
KEYS=("strip_chars","count_missing","bounded_deque")
@functools.lru_cache(maxsize=64)
def font(n,bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if bold else "segoeui.ttf"),n)
def fit(d,s,w,n,bold=False):
    for size in range(n,23,-1):
        f=font(size,bold)
        if d.textlength(s,font=f)<=w:return f
    raise ValueError("text overflow "+s)
def txt(d,s,x,y,w,n,color=INK,bold=False):
    d.text((x,y),s,font=fit(d,s,w,n,bold),fill=color)
def model(key,state,values):
    # The labels identify the data being displayed; values come from recorded events.
    if state==0:return [("Watch the result",["READY"],"neutral")],"The actual software output appears next."
    v=values[state-1]
    if key=="strip_chars":
        if state==1:return [("strip result",list(v) or ["EMPTY"],"warn")],"Matching characters vanish from both ends."
        if state==2:return [("Original string",list(v),"neutral")],"The string starts with abc and ends with ab."
        if state==3:return [("Characters to remove",v,"warn")],"A character set is not an exact prefix."
        if state==4:return [("removeprefix result",list(v),"good")],"Only the exact prefix is removed."
        if state==5:return [("strip",list(v[0]) or ["EMPTY"],"warn"),("removeprefix",list(v[1]),"good")],"Same input, different operations."
        return [("Original ends with ab",["YES" if v else "NO"],"good")],"Choose the operation for your intended result."
    if key=="bounded_deque":
        if state==1:return [("Retained items",v,"good")],"The oldest item is no longer present."
        if state==2:return [("Arrival order",v,"neutral")],"Four items arrive, in order."
        if state==3:return [("Maximum capacity",[v],"neutral")],"Only three items fit."
        if state==4:return [("Initial queue",v,"neutral")],"The queue is full before the next append."
        if state==5:return [("Before append",values[3],"neutral"),("After append",v,"good")],"Appending 4 drops the oldest item."
        return [("Oldest retained?",["YES" if v else "NO"],"warn")],"Not suitable for lossless storage."
    if key=="count_missing":
        if state in (1,3):return [("COUNT(v)",[v],"warn")],"Column count ignores missing values."
        if state==2:return [("Four source rows",v,"neutral")],"Two numbers and two missing values."
        if state==4:return [("COUNT(*)",[v],"good")],"The star form counts every row."
        if state==5:return [("Total rows",[v[0]],"good"),("Recorded / missing",v[1:],"neutral")],"Total = recorded + missing."
        return [("Counts equal?",["YES" if v else "NO"],"warn")],"Choose the count that fits the report."
    raise ValueError("unsupported topic")
def panel(key,state,values,w,h,age,progress):
    im=Image.new("RGB",(w,h),BG);d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,w-2,h-2),20,fill=BG,outline=EDGE,width=2)
    txt(d,"RESULT EXPLAINED",26,20,w-52,27,CYAN,True)
    groups,note=model(key,state,values)
    step=130 if len(groups)==2 else 155
    y=68 if len(groups)==2 else 88
    for j,(label,tokens,kind) in enumerate(groups):
        txt(d,label,26,y,w-52,29,MUTED,True)
        count=len(tokens);need(1<=count<=5,"token count")
        gap=12;tw=min(190,(w-52-gap*(count-1))//count);th=70 if len(groups)==2 else 105
        x=(w-count*tw-(count-1)*gap)//2
        for i,token in enumerate(tokens):
            # staggered entrance, 12 frames maximum; no result before source event.
            u=max(0,min(1,(age-i*2+1)/6))
            if u<=0:continue
            off=round(14*(1-u)**2)
            color=ORANGE if token is None or kind=="warn" else LIME if kind=="good" else CYAN
            a=x+i*(tw+gap);b=y+36+off
            d.rounded_rectangle((a,b,a+tw,b+th),14,fill="#24485F",outline=color,width=3)
            s="NULL" if token is None else str(token)
            f=fit(d,s,tw-16,48 if len(groups)==1 else 38,True)
            d.text((a+tw/2,b+th/2),s,font=f,fill=color,anchor="mm")
        y+=step
    txt(d,note,26,h-49,w-52,29,MUTED,False)
    d.rounded_rectangle((26,h-13,w-26,h-7),3,fill=EDGE)
    d.rounded_rectangle((26,h-13,26+max(1,round((w-52)*progress)),h-7),3,fill=LIME)
    return im
def geometry(r):
    # RC12 report's display_rect y was accidentally overwritten by the contact
    # sheet loop. Recompute the placement from the exact renderer's crop math.
    long=r["resolution"]==[1920,1080];cx,cy,cw,ch=r["source_crop"]
    mw,mh=(944,440) if long else (800,414)
    scale=min(mw/cw,mh/ch,2.0);dw=round(cw*scale/2)*2;dh=round(ch*scale/2)*2
    xx=(596-dw//2 if long else 484-dw//2)//2*2;yy=350 if long else 902
    return [xx,yy,dw,dh]
def run(work,key,out,ffmpeg):
    work=work.absolute();out=out.absolute()
    batch=load(work/"GENERIC_BATCH_QA.json");day=batch["day"]
    topic=next(t for t in selection(work,day) if t["topic"]==key)
    row=next(t for t in batch["slots"] if t["topic"]==key)
    folder=work/key;prior=work/row["video_relative_path"];old=prior.parent
    verified=render_check(folder,topic,day,old)
    need(all(verified[k]==row[k] for k in verified),"prior batch mismatch")
    fmt=topic["format"].upper();rp=old/("NEW_"+fmt+"_QA.json");r=load(rp);c=load(folder/"capture/LIVE_CAPTURE_QA.json")
    values=[e["result"] for e in c["events"]];starts=r["event_starts_frames"];total=r["frames"]
    need(len(starts)==7 and all(f/30>=e["actual_seconds"] for f,e in zip(starts[1:],c["events"])),"premature result")
    long=fmt=="LONG";px,py,w,h=(1120,294,704,510) if long else (72,354,824,390)
    xx,yy,dw,dh=geometry(r);need(xx+dw<=px or px+w<=xx or yy+dh<=py or py+h<=yy,"panel overlaps footage")
    out.mkdir(parents=True,exist_ok=False)
    final=out/("RC13_ANIMATED_"+fmt+".mp4")
    cmd=[ffmpeg,"-nostdin","-v","error","-i",str(prior),"-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-","-filter_complex_threads","1","-filter_complex",f"[0:v][1:v]overlay={px}:{py}:shortest=1[v]","-map","[v]","-map","0:a:0","-frames:v",str(total),"-c:v","libx264","-preset","ultrafast","-crf","17","-threads","2","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(final)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=out)
    try:
        for i in range(total):
            state=max(j for j,f in enumerate(starts) if f<=i)
            proc.stdin.write(panel(key,state,values,w,h,i-starts[state],(i+1)/total).tobytes())
        proc.stdin.close();need(proc.wait()==0,"encode failed")
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    inspect_video(final,r["resolution"],30,total,ffmpeg,True);audio=inspect_audio(final,ffmpeg,total*1600)
    with tempfile.TemporaryDirectory() as td:
        wavs=[Path(td)/f"{j}.wav" for j in range(2)]
        for v,a in zip((prior,final),wavs):subprocess.run([ffmpeg,"-nostdin","-v","error","-i",str(v),"-map","0:a:0","-ar","48000","-ac","1","-c:a","pcm_s16le",str(a)],check=True)
        need(np.array_equal(pcm(wavs[0]),pcm(wavs[1])),"audio changed")
    cap=cv2.VideoCapture(str(folder/"capture/DAILY_LIVE_CAPTURE.mp4"));a=cv2.VideoCapture(str(prior));v=cv2.VideoCapture(str(final));obs=[];motion=[]
    sw,sh=(480,270) if long else (360,640);picks=[0]+[min(total-1,f+12) for f in starts[1:]]
    sheet=Image.new("RGB",(2*sw,len(picks)*(sh+24)),"#09131F");d=ImageDraw.Draw(sheet)
    cx,cy,cw,ch=r["source_crop"]
    def frame(vid,i):
        vid.set(cv2.CAP_PROP_POS_FRAMES,i);ok,f=vid.read();need(ok,"frame decode");return f
    try:
        for j,i in enumerate(picks):
            oldf=frame(a,i);newf=frame(v,i)
            roi=cv2.cvtColor(newf[yy:yy+dh,xx:xx+dw],cv2.COLOR_BGR2GRAY);errors=[]
            for k in range(max(0,round(i/5)-1),min(c["frames"],round(i/5)+2)):
                z=frame(cap,k);ref=cv2.resize(cv2.cvtColor(z[cy:cy+ch,cx:cx+cw],cv2.COLOR_BGR2GRAY),(dw,dh),interpolation=cv2.INTER_LANCZOS4)
                errors.append(float(np.mean(cv2.absdiff(roi,ref))))
            need(errors and min(errors)<4,"source mismatch")
            # Check the caption area separately (including empty tails).
            bx,by,bw,bh=(96,828,1728,148) if long else (72,1385,824,174)
            err=float(np.mean(cv2.absdiff(oldf[by:by+bh,bx:bx+bw],newf[by:by+bh,bx:bx+bw])))
            need(err<4,"caption region changed")
            obs.append({"frame":i,"source_error":round(min(errors),4),"caption_error":round(err,4)})
            for k,im in enumerate((oldf,newf)):sheet.paste(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((sw,sh),Image.Resampling.LANCZOS),(k*sw,j*(sh+24)+24))
            d.text((6,j*(sh+24)+5),f"BEFORE / {i/30:.2f}s",fill="white");d.text((sw+6,j*(sh+24)+5),"RC13",fill="white")
        for start in starts[1:]:
            # sample animation motion independent of the small progress line
            first=frame(v,start)[py+65:py+h-60,px+20:px+w-20]
            later=frame(v,min(total-1,start+10))[py+65:py+h-60,px+20:px+w-20]
            delta=float(np.mean(cv2.absdiff(first,later)));need(delta>.3,"no entrance motion")
            motion.append({"start_frame":start,"delta":round(delta,4)})
    finally:cap.release();a.release();v.release()
    sheet.save(out/"comparison.jpg",quality=92)
    need(not approval_allows_exact_video({"approved_video_sha256":sha(final)},sha(final)),"unsigned release")
    result={"version":"1.0.0-rc13-phase1","topic":key,"format":topic["format"],"prior_batch_sha256":sha(work/"GENERIC_BATCH_QA.json"),"prior_report_sha256":sha(rp),"prior_sha256":sha(prior),"capture_sha256":c["capture_sha256"],"source_sha256":sha(Path(__file__)),"video_sha256":sha(final),"resolution":r["resolution"],"frames":total,"fps":30,"audio":audio,"pcm_identical":True,"source_rect":geometry(r),"prior_reported_rect":r["display_rect"],"panel_rect":[px,py,w,h],"event_starts_frames":starts,"actual_event_times_seconds":[e["actual_seconds"] for e in c["events"]],"source_checks":obs,"motion_checks":motion,"full_decode_pass":True,"human_playback_approved":False,"release_authorized":False}
    (out/"RC13_ANIMATION_QA.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8");print(json.dumps(result,indent=2),flush=True)
def load(p):return json.loads(p.read_text(encoding="utf8"))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--workspace",type=Path,required=True);p.add_argument("--topic",choices=KEYS,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--ffmpeg",required=True);a=p.parse_args();run(a.workspace,a.topic,a.out,a.ffmpeg)
