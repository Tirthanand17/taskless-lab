"""Continuous window-only capture at 6fps; record actual capture times and content changes."""
import argparse,ctypes,hashlib,json,subprocess,sys,time,uuid,shutil,os
from pathlib import Path
import cv2,numpy as np
from PIL import ImageStat
from window_bitmap_rc13 import WindowBitmap
import win32gui
from select_topics_rc12 import steps,load,BANK,validate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def main():
 ctypes.windll.user32.SetProcessDpiAwarenessContext.argtypes=[ctypes.c_void_p]
 ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
 p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--topic",type=Path,required=True);p.add_argument("--narration",type=Path,required=True);p.add_argument("--ffmpeg",required=True);a=p.parse_args()
 topic=load(a.topic); base=next(t for t in load(D/BANK) if t["id"]==topic["id"]);need(all(topic[k]==v for k,v in base.items()),"registered topic mismatch");validate(base)
 narr=json.loads(a.narration.read_text());need(narr["asr_screen_pass"] is True and narr["release_authorized"] is False,"narration review hold");count=__import__("math").ceil(narr["duration_seconds"]*6);out=a.out.absolute();out.mkdir(parents=True,exist_ok=False);title="FlowMinuteLive-"+uuid.uuid4().hex
 proc=subprocess.Popen(["C:/Windows/System32/conhost.exe",sys.executable,str(D/"live_generic_rc12.py"),str(out),title,str(a.topic.absolute()),str(a.narration.absolute())],cwd=out,creationflags=subprocess.CREATE_NEW_CONSOLE)
 writer=None
 raw=None
 window=None
 times=[];blank=[];retries=[]
 try:
  user=ctypes.windll.user32;user.FindWindowW.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p];user.FindWindowW.restype=ctypes.c_void_p
  deadline=time.monotonic()+25;h=0
  while time.monotonic()<deadline:
   h=user.FindWindowW("ConsoleWindowClass",title)
   if h and (out/"ready").exists():break
   time.sleep(.1)
  need(h and (out/"ready").exists(),"no dedicated console")
  # The mode/font update can resize the HWND asynchronously after ready.
  # Wait for a stable rectangle before allocating the capture bitmap.
  stable=None;since=time.monotonic();deadline=since+15
  while time.monotonic()<deadline:
   if win32gui.IsIconic(h):
    win32gui.ShowWindow(h,9);stable=None;since=time.monotonic();time.sleep(.2);continue
   rect=win32gui.GetWindowRect(h)
   if rect!=stable:stable=rect;since=time.monotonic()
   elif time.monotonic()-since>=1.5:break
   time.sleep(.1)
  else:raise RuntimeError("console geometry did not stabilize")
  window=WindowBitmap(h);im=window.grab();w,z=im.size;w-=w%2;z-=z%2
  print("Initial window",w,z,"std",float(np.asarray(im).std()),flush=True);need(w>=750 and z>=350 and np.asarray(im).std()>10,"bad window")
  video=out/"DAILY_LIVE_CAPTURE.mp4"
  # Decouple real-time sampling from compression. Preallocate a bounded raw spool.
  raw_path=out/"window.rgb";frame_bytes=w*z*3;required=count*frame_bytes
  need(required<=2_000_000_000 and shutil.disk_usage(out).free>required+1_000_000_000,"raw spool capacity")
  raw=open(raw_path,"w+b",buffering=1024*1024)
  raw.truncate(required);raw.seek(0)
  # A minimized HWND reports its icon rectangle, not its software pixels.
  # Restore only our uniquely named disposable console, once before recording.
  deadline=time.monotonic()+10
  while time.monotonic()<deadline:
   if win32gui.IsIconic(h):
    win32gui.ShowWindow(h,9);time.sleep(.15);continue
   try:
    im=window.grab()
    if im.size==window.size and max(ImageStat.Stat(im.resize((160,90))).stddev)>10 and not win32gui.IsIconic(h):break
   except OSError:pass
   time.sleep(.1)
  else:raise RuntimeError("dedicated console not ready after allocation")
  # Start the recording before the actual calculation. No cuts or per-page handshakes.
  start=time.monotonic();(out/"go").touch();times=[];blank=[];consecutive_blank=0;retries=[]
  for i in range(count):
   delay=start+i/6-time.monotonic()
   if delay>0:time.sleep(delay)
   need(user.FindWindowW("ConsoleWindowClass",title)==h,"window changed")
   need(not win32gui.IsIconic(h),"dedicated console minimized during capture")
   for attempt in range(4):
    try:
     im=window.grab();break
    except OSError as e:
     retries.append({"frame":i,"attempt":attempt+1,"error":str(e)})
     need(attempt<3,"window grab repeatedly failed")
     time.sleep(.025)
   need(im.size[0]//2*2==w and im.size[1]//2*2==z,"window resized")
   im=im.crop((0,0,w,z))
   times.append(round(time.monotonic()-start,5))
   if max(ImageStat.Stat(im.resize((160,90))).stddev)<=10:
    blank.append(i);consecutive_blank+=1
   else:consecutive_blank=0
   need(consecutive_blank<=3 and len(blank)<=20,"sustained blank screen")
   raw.write(im.tobytes())
   need(abs(times[-1]-i/6)<.35,"capture timing drift during sampling")
   if i and i%120==0:print("Captured seconds:",i/6,flush=True)

  need(raw.tell()==required,"raw spool size");raw.flush();raw.close();raw=None
  # No compression process was competing with capture. Preserve diagnostics on failure.
  subprocess.run([a.ffmpeg,"-nostdin","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{z}","-r","6","-i",str(raw_path),"-an","-c:v","libx264","-preset","ultrafast","-crf","18","-threads","2","-pix_fmt","yuv420p",str(video)],check=True,timeout=300)

  events=json.loads((out/"events.json").read_text())
  values=[e["result"] for e in events]
  need(values==[x["result"] for x in steps(topic)],"actual fixture results differ")
  subprocess.run([a.ffmpeg,"-nostdin","-v","error","-xerror","-i",str(video),"-f","null","-"],check=True)
  c=cv2.VideoCapture(str(video));n=0;last=None;changes=[]
  while True:
   ok,f=c.read()
   if not ok:break
   gray=cv2.resize(cv2.cvtColor(f[:350,:],cv2.COLOR_BGR2GRAY),(180,90))
   if last is not None:
    delta=float(np.mean(cv2.absdiff(gray,last)))
    if delta>.65:changes.append({"frame":n,"seconds":n/6,"delta":round(delta,4)})
   last=gray;n+=1
  c.release()
  need(n==count and len(changes)>=6 and changes[0]["seconds"]<=2 and any(1.5<=v["seconds"]<=3 for v in changes),"missing opening live changes")
  lag=max(abs(t-i/6) for i,t in enumerate(times));(out/"TIMING_DIAGNOSTICS.json").write_text(json.dumps({"times":times,"max_sample_lag_seconds":lag,"blank":blank,"retries":retries},indent=2),encoding="utf-8");print("Maximum sample lag",lag,flush=True);need(lag<.35,"capture timing drift")
  report={"version":"1.0.0-rc13-phase4","capture_backend":"Win32 PrintWindow dedicated HWND; reusable bitmap; raw spool then encode","method":"windows_classic_console_window_only_live","continuous":True,"scripted_demo":True,"dimensions":[w,z],"fps":6,"frames":n,"capture_sha256":sha(video),"events":events,"narration_report_sha256":sha(a.narration),"topic":topic["id"],"topic_sha256":sha(a.topic),"changes":changes,"capture_times_seconds":times,"transient_blank_frames":blank,"grab_retries":retries,"max_sample_lag_seconds":round(lag,5),"source_sha256":{k:sha(D/k) for k in ("live_generic_rc12.py","capture_gdi_rc13p4.py","select_topics_rc12.py","window_bitmap_rc13.py")},"release_authorized":False}
  for name in report["source_sha256"]:shutil.copyfile(D/name,out/name)
  (out/"LIVE_CAPTURE_QA.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
  raw_path.unlink()
  print(json.dumps({k:v for k,v in report.items() if k!="capture_times_seconds"},indent=2))
 except Exception as e:
  (out/"FAILURE_QA.json").write_text(json.dumps({"error":str(e),"times":times,"blank":blank,"retries":retries,"release_authorized":False},indent=2),encoding="utf8")
  raise
 finally:
  if raw is not None:raw.close()
  if window is not None:window.close()
  if writer is not None:writer.kill();writer.wait()
  if proc.poll() is None:proc.terminate()
if __name__=="__main__":main()
