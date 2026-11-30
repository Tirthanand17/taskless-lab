"""Portable exact-byte review transport. Never authorizes release or writes to YouTube."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
ANCHORS={"2026-12-04":"RC21_DEC04_HANDOFF_QA.json","2026-12-05":"RC23_DEC05_HANDOFF_QA.json"}
LIMIT=200_000_000
def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p,limit=LIMIT):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,"missing or unsafe file")
    return p.read_bytes()
def manifest(day):
    b=read(D/ANCHORS[day]);r=json.loads(b)
    need(r["day"]==day and r["release_ready_count"]==0 and r["youtube_uploads"]==r["youtube_schedules"]==0 and r["protected_main_artifact_available"] is False and len(r["items"])==3,"review scope")
    files={"HANDOFF_QA.json":digest(b)}
    for x in r["items"]:
        k=x["topic"];need(type(k) is str and re.fullmatch("[a-z_]+",k) and x["release_authorized"] is False,"topic scope")
        need(set(x["files"])=={"video.mp4","captions.srt","thumbnail.jpg","episode.json"},"file scope")
        for n,h in {**x["files"],"approval_template.json":x["approval_template_sha256"]}.items():
            name=k+"/"+n;need(name not in files and re.fullmatch("[a-f0-9]{64}",h),"duplicate or invalid hash")
            files[name]=h
    need(len(files)==16,"file count")
    return files
def verify_bundle(day,path):
    expected=manifest(day);need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=LIMIT,"unsafe archive")
    with zipfile.ZipFile(path) as z:
        info=z.infolist();names=[x.filename for x in info]
        need(len(names)==len(expected) and len(set(names))==len(names) and set(names)==set(expected),"unexpected archive members")
        need(sum(x.file_size for x in info)<=LIMIT and all(0<x.file_size<=LIMIT and not x.is_dir() and not (x.flag_bits&1) and (x.external_attr>>16)&0o170000 in (0,0o100000) for x in info),"unsafe archive contents")
        for x in info:
            with z.open(x) as f:
                h=hashlib.sha256();n=0
                for chunk in iter(lambda:f.read(1024*1024),b""):
                    n+=len(chunk);need(n<=x.file_size,"size changed");h.update(chunk)
            need(n==x.file_size and h.hexdigest()==expected[x.filename],"file hash mismatch")
    return {"schema":"FLOWMINUTE_RC24_REVIEW_BUNDLE_V1","day":day,"files_verified":len(expected),"bundle_sha256":digest(read(path)),"bundle_bytes":path.stat().st_size,"handoff_sha256":expected["HANDOFF_QA.json"],"review_only":True,"protected_main_artifact_available":False,"release_authorized":False}
def create(day,folder,out):
    expected=manifest(day);need(folder.is_dir() and not folder.is_symlink(),"review folder")
    need(not out.exists() and not out.is_symlink(),"output exists")
    total=0
    # Verify every allowed member before creating the archive; do not include logs or credentials.
    for n,h in expected.items():
        p=folder/n;need(not p.parent.is_symlink(),"linked folder")
        b=read(p);need(digest(b)==h,"source hash mismatch");total+=len(b)
    need(total<=LIMIT,"bundle size")
    with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_STORED) as z:
        for n,h in expected.items():
            b=read(folder/n);need(digest(b)==h,"source changed");z.writestr(n,b)
    return verify_bundle(day,out)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--day",required=True,choices=list(ANCHORS));p.add_argument("--bundle",required=True,type=Path);p.add_argument("--folder",type=Path);p.add_argument("--report",type=Path);a=p.parse_args()
    r=create(a.day,a.folder,a.bundle) if a.folder else verify_bundle(a.day,a.bundle)
    if a.report:
        with a.report.open("x",encoding="utf8") as f:json.dump(r,f,indent=2);f.write("\n")
    print(json.dumps(r,indent=2))
