"""Real isolated Xvfb/xterm capture. No desktop access or Windows HWND.
The private virtual display is created by xvfb-run for every recording.
"""
import argparse,json,math,os,shutil,subprocess,sys,tempfile,time
from pathlib import Path
import numpy as np,cv2
from PIL import ImageGrab,features
from production_review_rc6 import sha,exact,need,inspect_video
from replenish_rc17 import steps,ROLES,D,load
from run_daily_rc10 import save
W,H,FPS=900,540,6
SOURCES=("capture_monotonic_rc17.py","replenish_rc17.py","select_topics_rc12.py")
def worker(out,topic,narration):
    t=load(topic);n=load(narration)
    def page(lines):
        print("\033[2J\033[H"+"\n".join(lines),end="",flush=True)
    page([" FLOWMINUTE | LOCAL TEST",""," Input: "+repr(t["input"]),""," Running actual experiment..."])
    (out/"ready").touch()
    deadline=time.monotonic()+30
    while not (out/"go").exists():
        need(time.monotonic()<deadline,"capture handshake");time.sleep(.005)
    start=time.monotonic();events=[]
    save(out/"worker_start.json",{"monotonic":start})
    for i,role in enumerate(ROLES):
        target=.4 if i==0 else 2.0 if i==1 else n["scene_timeline"][i]["start_frame"]/30+.15
        while time.monotonic()-start<target:time.sleep(.005)
        r=steps(t)[i]
        page([" FLOWMINUTE | "+role.upper(),""," "+r["command"],""," Result:"," "+repr(r["result"]),""," "+t["head"][i]])
        events.append({"id":role,"planned_seconds":target,"actual_seconds":round(time.monotonic()-start,4),"result":r["result"]})
    save(out/"events.json",events)
    while time.monotonic()-start<n["duration_seconds"]+3:time.sleep(.05)
def inside(out,topic,narration):
    need(sys.platform.startswith("linux") and os.environ.get("DISPLAY","").startswith(":") and os.environ.get("XAUTHORITY"),"private virtual display required")
    out.mkdir(parents=True,exist_ok=False);t=load(topic);n=load(narration)
    need(n["all_exact_token_matches"] is True and n["release_authorized"] is False,"narration gate")
    count=math.ceil(n["frames_at_30fps"]/5);need(60<=count<=900,"capture length")
    terminal=subprocess.Popen(["xterm","-geometry","58x17+0+0","-fa","DejaVu Sans Mono","-fs","17","-fg","#f3f7fc","-bg","#101923","-b","10","-bw","0","-xrm","XTerm*cursorBlink:false","-e",sys.executable,str(Path(__file__).resolve()),"worker",str(out),str(topic),str(narration)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    reader=None;times=[];changes=[];blank=[]
    try:
        deadline=time.monotonic()+20
        while not (out/"ready").exists():
            need(terminal.poll() is None and time.monotonic()<deadline,"xterm worker not ready");time.sleep(.05)
        time.sleep(.3)
        with tempfile.TemporaryDirectory(prefix="flowminute-xvfb-") as tmp:
            raw=Path(tmp)/"capture.rgb";size=W*H*3
            need(features.check_feature("xcb"),"Pillow XCB unavailable")
            need(shutil.disk_usage(tmp).free>count*size+500_000_000,"spool capacity")
            # Acquire actual root pixels of the private Xvfb display on a monotonic clock.
            # FFmpeg only encodes the accepted spool afterward, never supplies timing.
            im=ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).convert("RGB")
            need(im.size==(W,H),"virtual display geometry")
            with raw.open("wb") as fp:
                start=time.monotonic();(out/"go").touch()
                for i in range(count):
                    target=start+i/FPS
                    while time.monotonic()<target:time.sleep(min(.004,max(0,target-time.monotonic())))
                    im=ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).convert("RGB")
                    times.append(round(time.monotonic()-start,5))
                    need(im.size==(W,H),"virtual display geometry changed")
                    need(abs(times[-1]-i/FPS)<.35,"capture timing drift")
                    data=im.tobytes();need(len(data)==size,"raw frame bytes");fp.write(data)
                    a=np.frombuffer(data,dtype=np.uint8).reshape(H,W,3);g=cv2.resize(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),(180,90))
                    if float(g.std())<10:blank.append(i)
                    if i:
                        delta=float(np.mean(cv2.absdiff(g,last)))
                        if delta>.65:changes.append({"frame":i,"seconds":i/FPS,"delta":round(delta,4)})
                    last=g
                    if i and i%120==0:print("Captured seconds:",i/FPS,flush=True)
            need(raw.stat().st_size==count*size,"raw capture bytes")
            video=out/"DAILY_LIVE_CAPTURE.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i",str(raw),"-an","-c:v","libx264","-preset","ultrafast","-crf","18","-threads","2","-pix_fmt","yuv420p",str(video)],check=True,timeout=300)
        events=load(out/"events.json");offset=load(out/"worker_start.json")["monotonic"]-start
        need(0<=offset<.2,"worker start timing")
        for e in events:e["actual_seconds"]=round(e["actual_seconds"]+offset,4)
        need([e["result"] for e in events]==[r["result"] for r in steps(t)],"fixture result")
        need(not blank and len(changes)>=6 and changes[0]["seconds"]<=2 and any(1.5<=v["seconds"]<=3 for v in changes),"missing opening live changes")
        for e in events:need(any(e["actual_seconds"]-.02<=times[x["frame"]]<=e["actual_seconds"]+.55 for x in changes),"event not visible")
        inspect_video(video,[W,H],FPS,count,"ffmpeg",False)
        r={"version":"1.0.0-rc17","method":"xvfb_xterm_xcb_monotonic_ffmpeg","capture_backend":"isolated Xvfb / xterm / Pillow XCB monotonic sampler","continuous":True,"scripted_demo":True,"dimensions":[W,H],"fps":FPS,"frames":count,"capture_sha256":sha(video),"events":events,"narration_report_sha256":sha(narration),"topic":t["id"],"topic_sha256":sha(topic),"changes":changes,"capture_times_seconds":times,"transient_blank_frames":blank,"grab_retries":[],"max_sample_lag_seconds":round(max(abs(v-i/FPS) for i,v in enumerate(times)),5),"source_sha256":{s:sha(D/s) for s in SOURCES},"release_authorized":False}
        for name in SOURCES:shutil.copyfile(D/name,out/name)
        save(out/"LIVE_CAPTURE_QA.json",r);print(json.dumps({k:v for k,v in r.items() if k!="capture_times_seconds"},indent=2),flush=True)
    except Exception as e:
        save(out/"FAILURE_QA.json",{"error":str(e),"frames_sampled":len(times),"times":times,"changes":changes,"blank":blank,"release_authorized":False});raise
    finally:
        if reader is not None and reader.poll() is None:reader.kill();reader.wait()
        if terminal.poll() is None:terminal.terminate();terminal.wait(timeout=10)
def main():
    if len(sys.argv)==5 and sys.argv[1] in ("worker","inside"):
        (worker if sys.argv[1]=="worker" else inside)(*map(Path,sys.argv[2:]));return
    p=argparse.ArgumentParser();p.add_argument("--topic",required=True,type=Path);p.add_argument("--narration",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    env=dict(os.environ);env.pop("DISPLAY",None);env.pop("XAUTHORITY",None)
    subprocess.run(["xvfb-run","-a","-s",f"-screen 0 {W}x{H}x24 -nolisten tcp",sys.executable,str(Path(__file__).resolve()),"inside",str(a.out.absolute()),str(a.topic.absolute()),str(a.narration.absolute())],env=env,check=True,timeout=400)
if __name__=="__main__":main()
