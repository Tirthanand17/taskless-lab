"""Console-free Windows scheduled launcher; local logs, bounded child, no publishing."""
import argparse,datetime as dt,json,os,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(path,obj):
    tmp=path.with_suffix(".tmp")
    if path.is_symlink() or tmp.is_symlink():raise ValueError("unsafe trace path")
    tmp.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf8")
    os.replace(tmp,path)
def run(q,assets,ffmpeg):
    if not q.is_dir() or q.is_symlink():raise ValueError("queue folder")
    lock=q/"rc27-launch.lock";lock.mkdir()
    try:
        trace=q/"RC27_LAUNCH_STATUS.json"
        logdir=q/"rc27-launch-logs";logdir.mkdir(exist_ok=True)
        if logdir.is_symlink():raise ValueError("unsafe log folder")
        log=logdir/(dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".log")
        state={"schema":"FLOWMINUTE_RC27_LAUNCH_V1","started_at_utc":stamp(),"status":"STARTING","log":log.name,"review_only":True,"release_authorized":False}
        save(trace,state)
        try:
            exe=Path(sys.executable).with_name("python.exe")
            if not exe.is_file():raise ValueError("python executable")
            env=os.environ.copy();env["PYTHONUNBUFFERED"]="1"
            env["PYTHONPATH"]=str(D.parents[1])
            with log.open("xb") as f:
                cmd=[str(exe),"-u",str(D/"scheduled_queue_rc27.py"),"--queue",str(q),"--assets",str(assets),"--ffmpeg",str(ffmpeg)]
                state.update(status="RUNNING");save(trace,state)
                result=subprocess.run(cmd,cwd=D,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),timeout=2400)
            state.update(status="COMPLETE" if result.returncode==0 else "FAILED",child_exit_code=result.returncode)
            return result.returncode
        except Exception as e:
            state.update(status="FAILED",error_type=type(e).__name__);return 1
        finally:
            state["finished_at_utc"]=stamp();save(trace,state)
    finally:lock.rmdir()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--queue",required=True,type=Path);p.add_argument("--assets",required=True,type=Path);p.add_argument("--ffmpeg",required=True);a=p.parse_args()
    raise SystemExit(run(a.queue,a.assets,a.ffmpeg))
