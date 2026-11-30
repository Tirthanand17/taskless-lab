"""Owner-operated browser consent for READ-ONLY inventory, not publishing.
Run from an isolated venv; never print or commit OAuth material.
"""
import argparse,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCOPE="https://www.googleapis.com/auth/youtube.readonly"
CHANNEL="UCCcL9Q_jqVq6LJmnYUSAFZA"
def need(ok,msg):
    if not ok:raise ValueError(msg)
def outside_repo(p):
    p=p.absolute()
    need(not p.is_symlink() and not p.resolve().is_relative_to(ROOT),"credential path must be outside repo")
    return p
def client_config(p):
    p=outside_repo(p)
    need(p.is_file() and 0<p.stat().st_size<=32000,"client file")
    d=json.loads(p.read_text("utf8"))
    need(type(d) is dict and set(d)=={"installed"} and type(d["installed"]) is dict,"desktop OAuth client required")
    c=d["installed"]
    need(c.get("auth_uri")=="https://accounts.google.com/o/oauth2/auth" and c.get("token_uri")=="https://oauth2.googleapis.com/token" and type(c.get("client_id")) is str and c["client_id"].endswith(".apps.googleusercontent.com") and type(c.get("client_secret")) is str,"Google desktop client configuration")
    return d
def reauth(client,out):
    cfg=client_config(client);out=outside_repo(out)
    need(not out.exists() and out.parent.is_dir() and not out.parent.is_symlink(),"fresh private output")
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from scripts.owner_youtube_readback_b4f2 import verify_authenticated_owner_channel
    flow=InstalledAppFlow.from_client_config(cfg,scopes=[SCOPE])
    credentials=flow.run_local_server(host="127.0.0.1",port=0,open_browser=True,authorization_prompt_message="",success_message="Consent returned. Check the local terminal for owner channel verification.",access_type="offline",prompt="consent",timeout_seconds=300)
    granted=credentials.granted_scopes or credentials.scopes
    need(set(granted or [])=={SCOPE} and bool(credentials.refresh_token),"read-only offline grant required")
    yt=build("youtube","v3",credentials=credentials,cache_discovery=False)
    verify_authenticated_owner_channel(yt,CHANNEL)
    # The actual owner must approve the OAuth consent. No secret in stdout.
    fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf8") as f:f.write(credentials.to_json())
    return {"status":"OWNER_CHANNEL_READONLY_VERIFIED","publish_authorized":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--client",required=True,type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--confirm-readonly-consent",action="store_true");a=p.parse_args()
    try:
        need(a.confirm_readonly_consent,"owner consent required")
        print(json.dumps(reauth(a.client,a.out)))
    except Exception:
        raise SystemExit("Read-only credential renewal refused or incomplete. No publication authorized.") from None
if __name__=="__main__":main()
