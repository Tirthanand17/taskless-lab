"""Protected read-only owner inventory for a registered future production date.
Never logs credentials, raw HTTP failures, titles or video IDs.
"""
import argparse,hashlib,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
from autopilot.branch1_ops_inventory_rc22 import scan,registry
from autopilot.branch1_ops_inventory_rc14 import need
from autopilot.daily_cloud_plan import PUBLISH_SLOTS
from autopilot.core import CHANNEL_ID
from scripts.owner_youtube_readback_b4f2 import verify_authenticated_owner_channel,OwnerYouTubeReadbackRefused
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"motion-v2/b1v10"
def candidates(day):
    p=json.loads((D/"RC22_REVIEW_QUEUE_POLICY.json").read_text("utf8"))
    jobs=[j for j in p["jobs"] if j["day"]==day];need(len(jobs)==1,"registered day")
    j=jobs[0];a=D/j["anchor"]
    need(a.parent==D and a.is_file() and not a.is_symlink(),"anchor")
    raw=a.read_bytes();need(hashlib.sha256(raw).hexdigest()==j["anchor_sha256"],"selection hash")
    r=json.loads(raw);need(r["day"]==day and r["release_authorized"] is False and len(r["selected"])==3,"selection scope")
    out=[]
    for x,t,slot in zip(r["selected"],j["topics"],PUBLISH_SLOTS):
        k="fm_"+day.replace("-","")+"_"+x["topic"]+"_"+x["format"]
        need(x["topic"]==t["id"] and x["title"]==t["title"] and x["slot"]==slot[0] and x["format"]==slot[1] and k in registry(),"candidate identity")
        due=datetime.fromisoformat(day+"T"+slot[2]+":00+05:30").astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        out.append({"episode_id":k,"title":x["title"],"publish_at_utc":due})
    return out
def check(youtube,day,now):
    verify_authenticated_owner_channel(youtube,CHANNEL_ID)
    return scan(youtube,candidates(day),now=now)
def main(day):
    need(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REF")=="refs/heads/main" and os.environ.get("GITHUB_REPOSITORY")=="Tirthanand17/taskless-lab" and os.environ.get("FLOWMINUTE_READONLY_RECOVERY_ENABLED")=="true" and os.environ.get("PUBLISH_ENABLED")=="false","protected read-only runtime")
    token=os.environ.get("YOUTUBE_TOKEN_JSON")
    need(token and len(token)<=16000,"owner credential unavailable")
    out=Path(os.environ["RUNNER_TEMP"])/"flowminute-rc22-owner-inventory.json"
    need(not out.exists() and not out.is_symlink(),"output exists")
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    yt=build("youtube","v3",credentials=Credentials.from_authorized_user_info(json.loads(token)),cache_discovery=False)
    report=check(yt,day,datetime.now(timezone.utc))
    with out.open("x",encoding="utf8") as f:json.dump(report,f,indent=2)
    out.chmod(0o600)
    print("RC22 OWNER INVENTORY COMPLETE",report["uploads_scanned"],"NO YOUTUBE MUTATION")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--day",required=True);args=p.parse_args()
    try:main(args.day)
    except OwnerYouTubeReadbackRefused as e:
        print("OWNER INVENTORY UNVERIFIED",e.safe_auth_failure or ("HTTP_"+str(e.safe_http_status) if e.safe_http_status else "OWNER_READBACK_REFUSED"),file=sys.stderr)
        raise SystemExit(2) from None
    except Exception:
        print("OWNER INVENTORY UNVERIFIED: protected runtime, credentials, date or completeness gate blocked",file=sys.stderr)
        raise SystemExit(2) from None
