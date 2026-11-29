"""Exact review receipt for the private Xvfb monotonic XCB capture backend.
Checks local source/evidence integrity, not independent authentication or approval.
"""
import hashlib,json,math,re
from pathlib import Path
from autopilot.branch1_recovery import validate_creative,require
SCHEMA="FLOWMINUTE_B1_MONOTONIC_XCB_CAPTURE_V3"
METHOD="xvfb_xterm_xcb_monotonic_ffmpeg"
BACKEND="isolated Xvfb / xterm / Pillow XCB monotonic sampler"
SOURCES={"capture_monotonic_rc19.py","replenish_rc19.py","select_topics_rc12.py"}
ROOT=Path(__file__).resolve().parents[1]/"motion-v2/b1v10"
def digest(p,limit):
    require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,"UNSAFE_XCB_FILE")
    return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(brief,capture,receipt,evidence,fixture):
    summary=validate_creative(brief)
    r=json.loads(receipt.read_text("utf8")) if digest(receipt,8191) else None
    e=json.loads(evidence.read_text("utf8")) if digest(evidence,200000) else None
    require(type(r) is dict and set(r)=={"schema","episode_id","capture_method","capture_sha256","capture_bytes","evidence_sha256","fixture_sha256","private_data","release_approved","youtube_uploads"},"XCB_RECEIPT_SCHEMA")
    require(r["schema"]==SCHEMA and r["episode_id"]==brief["episode_id"] and r["capture_method"]==METHOD and r["private_data"] is False and r["release_approved"] is False and type(r["youtube_uploads"]) is int and r["youtube_uploads"]==0,"XCB_RECEIPT_SCOPE")
    require(type(r["capture_bytes"]) is int and 30000<=r["capture_bytes"]==capture.stat().st_size<=100000000 and r["capture_sha256"]==digest(capture,100000000) and r["evidence_sha256"]==digest(evidence,200000) and r["fixture_sha256"]==digest(fixture,200000),"XCB_EXACT_BYTES")
    fields={"version","method","capture_backend","continuous","scripted_demo","dimensions","fps","frames","capture_sha256","events","narration_report_sha256","topic","topic_sha256","changes","capture_times_seconds","transient_blank_frames","grab_retries","max_sample_lag_seconds","source_sha256","release_authorized"}
    require(type(e) is dict and set(e)==fields and e["version"]=="1.0.0-rc19" and e["method"]==METHOD and e["capture_backend"]==BACKEND and e["continuous"] is True and e["scripted_demo"] is True and e["release_authorized"] is False and e["capture_sha256"]==r["capture_sha256"],"XCB_EVIDENCE_SCOPE")
    require(type(e["topic"]) is str and re.fullmatch("[a-z_]+",e["topic"]) and brief["episode_id"].endswith("_"+e["topic"]+"_"+brief["format"]),"XCB_TOPIC")
    require(e["dimensions"]==[900,540] and type(e["fps"]) is int and e["fps"]==6 and type(e["frames"]) is int and e["frames"]==math.ceil(round(brief["duration_seconds"]*30)/5) and 60<=e["frames"]<=900 and e["transient_blank_frames"]==[] and e["grab_retries"]==[],"XCB_FRAME_SCOPE")
    t=e["capture_times_seconds"]
    require(type(t) is list and len(t)==e["frames"] and all(type(v) in (float,int) and math.isfinite(v) and v>=0 for v in t) and all(b>a for a,b in zip(t,t[1:])),"XCB_CLOCK")
    lag=max(abs(v-i/6) for i,v in enumerate(t))
    require(lag<.35 and type(e["max_sample_lag_seconds"]) in (float,int) and abs(lag-e["max_sample_lag_seconds"])<.00002,"XCB_CLOCK_DRIFT")
    require(type(e["source_sha256"]) is dict and set(e["source_sha256"])==SOURCES,"XCB_SOURCE_SET")
    for name,h in e["source_sha256"].items():
        require(h==digest(ROOT/name,200000)==digest(evidence.parent/name,200000),"XCB_SOURCE_HASH")
    changes=e["changes"]
    require(type(changes) is list and 6<=len(changes)<e["frames"],"XCB_CHANGES")
    for c in changes:
        require(type(c) is dict and set(c)=={"frame","seconds","delta"} and type(c["frame"]) is int and 0<c["frame"]<e["frames"] and c["seconds"]==c["frame"]/6 and type(c["delta"]) in (float,int) and math.isfinite(c["delta"]) and c["delta"]>.65,"XCB_CHANGE")
    require(all(b["frame"]>a["frame"] for a,b in zip(changes,changes[1:])) and changes[0]["seconds"]<=2 and any(1.5<=x["seconds"]<=3 for x in changes),"XCB_OPENING")
    f=json.loads(fixture.read_text("utf8"));ev=e["events"]
    require(type(f) is list and type(ev) is list and len(f)==len(ev)==6,"XCB_EVENT_COUNT")
    for i,(x,y) in enumerate(zip(ev,f)):
        require(type(x) is dict and set(x)=={"id","planned_seconds","actual_seconds","result"} and x["id"]==("hook","demonstration","cause","fix","payoff","takeaway")[i] and x["result"]==y["result"],"XCB_EVENT_RESULT")
        a=x["actual_seconds"];p=x["planned_seconds"]
        require(type(a) in (int,float) and type(p) in (int,float) and math.isfinite(a) and math.isfinite(p) and 0<=p<=a<brief["duration_seconds"] and a-p<.35 and (i==0 or a>ev[i-1]["actual_seconds"]) and any(a-.02<=t[c["frame"]]<=a+.55 for c in changes),"XCB_EVENT_TIME")
    return {**summary,"capture_status":"MONOTONIC_XCB_HASH_VERIFIED_REVIEW_ONLY","capture_sha256":r["capture_sha256"],"owner_approval":False}
