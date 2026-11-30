"""Private owner-curated feedback intake, coverage and conservative editorial hypotheses."""
import argparse,csv,datetime as dt,hashlib,json,re
from pathlib import Path
from autopilot.branch1_age_matched_learning import HEADER,ANCHORS,read_csv,summary,age_anchor
from autopilot.branch1_recovery import SERIES,VIDEO,require
ROOT=Path(__file__).resolve().parents[1]
UTC=dt.timezone.utc
REGISTRY_HEADER=("video_id","cohort","format","series","duration_seconds","actual_public_at_utc")
OBS_HEADER=HEADER+("observed_at_utc",)
def utc(x):
    require(type(x) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",x) is not None,"UTC_REQUIRED")
    return dt.datetime.strptime(x,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
def iso(x):return x.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
def private_path(p):
    p=p.absolute()
    require(not p.is_symlink() and not p.resolve().is_relative_to(ROOT),"PRIVATE_FILE_OUTSIDE_REPO_REQUIRED")
    return p
def csv_rows(path,header):
    path=private_path(path);require(path.is_file() and 0<path.stat().st_size<=400000,"INVALID_CSV")
    with path.open("r",encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f);require(tuple(reader.fieldnames or ())==header,"UNEXPECTED_CSV_COLUMNS")
        rows=[]
        for r in reader:
            require(None not in r and all(type(v) is str for v in r.values()) and len(rows)<1500,"INVALID_CSV_ROW")
            rows.append(r)
        return rows
def registry(path,now):
    rows=csv_rows(path,REGISTRY_HEADER);out={}
    for r in rows:
        k=r["video_id"];require(VIDEO.fullmatch(k) is not None and k not in out and r["cohort"] in ("baseline","pilot") and r["format"] in ("short","long") and r["series"] in SERIES,"INVALID_REGISTRY_IDENTITY")
        require(re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,5})?",r["duration_seconds"]) is not None,"INVALID_DURATION")
        length=float(r["duration_seconds"]);require(10<=length<=(180 if r["format"]=="short" else 7200),"INVALID_DURATION")
        published=utc(r["actual_public_at_utc"]);require(published<=now,"NOT_YET_PUBLISHED")
        out[k]={**r,"published":published,"length":length}
    return out
def coverage(reg,seen,now):
    counts={"captured":0,"due":0,"missed":0,"upcoming":0}
    for k,r in reg.items():
        for age,span in ANCHORS:
            low=r["published"]+dt.timedelta(hours=age-span);high=r["published"]+dt.timedelta(hours=age+span)
            status="captured" if (k,age) in seen else "missed" if now>high else "due" if now>=low else "upcoming"
            counts[status]+=1
    return counts
def feedback(registry_file,observations_file,now):
    require(now.tzinfo is not None,"CLOCK_REQUIRED")
    reg=registry(registry_file,now);rows=csv_rows(observations_file,OBS_HEADER);seen=set();clean=[]
    for r in rows:
        k=r["video_id"];require(k in reg,"VIDEO_NOT_IN_OWNER_REGISTRY");m=reg[k]
        require(all(r[x]==m[x] for x in ("cohort","format","series")) and float(r["duration_seconds"])==m["length"],"COHORT_OR_FORMAT_CHANGED")
        obs=utc(r["observed_at_utc"]);require(m["published"]<=obs<=now,"INVALID_OBSERVATION_CLOCK")
        actual=(obs-m["published"]).total_seconds()/3600
        require(re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,5})?",r["age_hours"]) is not None and abs(float(r["age_hours"])-actual)<=.01,"AGE_CLOCK_MISMATCH")
        age=age_anchor(actual);require((k,age) not in seen,"DUPLICATE_AGE");seen.add((k,age))
        clean.append({x:r[x] for x in HEADER})
    c=coverage(reg,seen,now);report=None;actions=[]
    if clean:
        import tempfile
        # Only curated rows, local temporary copy; no external API or publication.
        with tempfile.TemporaryDirectory(prefix="fm-private-feedback-") as t:
            p=Path(t)/"rows.csv"
            with p.open("w",encoding="utf8",newline="") as f:
                w=csv.DictWriter(f,fieldnames=HEADER);w.writeheader();w.writerows(clean)
            report=summary(read_csv(p))
        groups={}
        for x in report["comparisons"]:
            v=x["pilot_minus_baseline_percentage_points"]
            if v is not None:groups.setdefault((x["format"],x["series"]),[]).append((x["age_target_hours"],v))
        for (fmt,series),values in sorted(groups.items()):
            # Two age windows with consistent direction, not independent replicates.
            vals=[v for _,v in values]
            if len(vals)<2:action="COLLECT_MORE_AGE_WINDOWS"
            elif all(v<0 for v in vals):action="TEST_FIRST_FRAME_AND_HOOK" if fmt=="short" else "TEST_FIRST_30_SECONDS_AND_PROMISE"
            elif all(v>0 for v in vals):action="RETAIN_AS_HYPOTHESIS_AND_REPLICATE"
            else:action="MIXED_SIGNAL_COLLECT_MORE"
            actions.append({"format":fmt,"series":series,"eligible_age_windows":[a for a,_ in values],"action":action,"automatic_change":False})
    return {"schema":"FLOWMINUTE_RC26_FEEDBACK_V1","as_of_utc":iso(now),"status":"OWNER_CURATED_DESCRIPTIVE_ONLY" if clean else "WAITING_FOR_OWNER_STUDIO_OBSERVATIONS","registered_videos":len(reg),"observations":len(clean),"coverage":c,"source_authenticated_by_tool":False,"analytics":report,"recommendations":actions,"change_cadence":False,"audience_recovery_proven":False,"youtube_uploads":0,"youtube_schedules":0}
def templates(folder):
    folder=private_path(folder);folder.mkdir(parents=True,exist_ok=False)
    for name,header in (("video_registry.csv",REGISTRY_HEADER),("studio_observations.csv",OBS_HEADER)):
        with (folder/name).open("x",newline="",encoding="utf8") as f:csv.writer(f).writerow(header)
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="mode",required=True)
    t=s.add_parser("templates");t.add_argument("--folder",type=Path,required=True)
    a=s.add_parser("analyze")
    for name in ("registry","observations","out"):a.add_argument("--"+name,type=Path,required=True)
    args=p.parse_args()
    if args.mode=="templates":templates(args.folder);return
    out=private_path(args.out);require(not out.exists(),"OUTPUT_EXISTS")
    r=feedback(args.registry,args.observations,dt.datetime.now(UTC))
    with out.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print(json.dumps({k:r[k] for k in ("status","registered_videos","observations","coverage","audience_recovery_proven")}))
if __name__=="__main__":
    try:main()
    except Exception:raise SystemExit("Feedback input refused; no metrics or private values logged") from None
