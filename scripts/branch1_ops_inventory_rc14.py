"""Protected owner read-only pre-release inventory for the exact RC14 handoff."""
import json,os,sys
from datetime import datetime,timezone
from pathlib import Path
from autopilot.branch1_ops_inventory_rc14 import scan,TOPICS
ROOT=Path(__file__).resolve().parents[1]
def main():
    if (os.environ.get("GITHUB_ACTIONS")!="true" or os.environ.get("GITHUB_REF")!="refs/heads/main"
        or os.environ.get("GITHUB_REPOSITORY")!="Tirthanand17/taskless-lab"
        or os.environ.get("FLOWMINUTE_READONLY_RECOVERY_ENABLED")!="true"
        or os.environ.get("PUBLISH_ENABLED")!="false"):
        raise ValueError("protected owner readonly runtime required")
    token=os.environ.get("YOUTUBE_TOKEN_JSON")
    if not token or len(token)>16000:raise ValueError("owner credential unavailable")
    out=Path(os.environ["RUNNER_TEMP"])/"flowminute-rc14-owner-inventory.json"
    if out.exists() or out.is_symlink():raise ValueError("output exists")
    r=json.loads((ROOT/"motion-v2/b1v10/RC14_HANDOFF_QA.json").read_text(encoding="utf8"))
    if r["release_ready_count"]!=0 or {x["episode_id"] for x in r["items"]}!=set(TOPICS):raise ValueError("handoff scope")
    candidates=[{"episode_id":x["episode_id"],"title":x["title"],"publish_at_utc":x["proposed_publish_at_utc"]} for x in r["items"]]
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    credentials=Credentials.from_authorized_user_info(json.loads(token))
    yt=build("youtube","v3",credentials=credentials,cache_discovery=False)
    report=scan(yt,candidates,now=datetime.now(timezone.utc))
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf8");out.chmod(0o600)
    print("RC14 OWNER INVENTORY COMPLETE",report["uploads_scanned"],"NO YOUTUBE MUTATION")
if __name__=="__main__":
    try:main()
    except Exception:
        print("RC14 OWNER INVENTORY UNVERIFIED: authorization, date or completeness gate blocked",file=sys.stderr)
        raise SystemExit(2) from None
