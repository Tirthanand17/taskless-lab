"""Encrypted exact review transport; no authorization or YouTube calls."""
import argparse,hashlib,json,os,re,tempfile,zipfile
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"motion-v2/b1v10"
import sys
sys.path.insert(0,str(D))
from bundle_review_rc24 import verify_bundle,manifest,ANCHORS,LIMIT
MAGIC=b"FMRC25\x00"
NAMES={"video.mp4","captions.srt","thumbnail.jpg"}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def key():
    v=os.environ.get("FLOWMINUTE_REVIEW_TRANSPORT_KEY_HEX","")
    need(re.fullmatch("[a-f0-9]{64}",v) is not None,"transport key unavailable")
    return bytes.fromhex(v)
def aad(day):
    need(day in ANCHORS,"unregistered day")
    return MAGIC+day.encode("ascii")
def read(p,limit):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,"unsafe input")
    return p.read_bytes()
def write(p,b):
    need(not p.exists() and not p.is_symlink(),"output exists")
    with p.open("xb") as f:f.write(b)
def seal(day,bundle,out,k):
    r=verify_bundle(day,bundle);raw=read(bundle,LIMIT);need(sha(raw)==r["bundle_sha256"],"bundle changed")
    nonce=os.urandom(12);write(out,MAGIC+nonce+AESGCM(k).encrypt(nonce,raw,aad(day)))
    return {"day":day,"sealed_sha256":sha(read(out,LIMIT+64)),"review_only":True,"release_authorized":False}
def open_verified(day,sealed,k,folder):
    raw=read(sealed,LIMIT+64);need(raw.startswith(MAGIC) and len(raw)>len(MAGIC)+28,"sealed format")
    i=len(MAGIC);data=AESGCM(k).decrypt(raw[i:i+12],raw[i+12:],aad(day))
    p=folder/"bundle.zip";write(p,data)
    r=verify_bundle(day,p)
    return p,r
def verify(day,sealed,k):
    with tempfile.TemporaryDirectory() as tmp:
        _,r=open_verified(day,sealed,k,Path(tmp))
        return {**r,"sealed_sha256":sha(read(sealed,LIMIT+64)),"encrypted_transport_verified":True}
def extract(day,sealed,k,episode,metadata,out):
    need(out.is_dir() and not out.is_symlink(),"output folder")
    r=json.loads((D/ANCHORS[day]).read_text("utf8"))
    rows=[x for x in r["items"] if x["episode_id"]==episode]
    need(len(rows)==1,"unregistered episode");row=rows[0];topic=row["topic"]
    need(metadata.name==episode+".json" and sha(read(metadata,2000000))==row["files"]["episode.json"],"exact metadata mismatch")
    for n in NAMES:need(not (out/n).exists() and not (out/n).is_symlink(),"output exists")
    with tempfile.TemporaryDirectory() as tmp:
        bundle,_=open_verified(day,sealed,k,Path(tmp))
        with zipfile.ZipFile(bundle) as z:
            for n in sorted(NAMES):
                b=z.read(topic+"/"+n);need(sha(b)==row["files"][n],"media mismatch");write(out/n,b)
    return {"day":day,"episode_id":episode,"files_verified":3,"review_only":True,"release_authorized":False}
def dispatch_extract():
    env=os.environ;art=env["FM_ARTIFACT_NAME"]
    need(re.fullmatch(r"flowminute-rc25-sealed-2026-12-0[45]",art) is not None,"sealed artifact name")
    day=art[-10:];meta=ROOT/env["FM_EPISODE"]
    need(meta.parent==ROOT/"content/episodes" and not meta.parent.is_symlink(),"metadata path")
    need([env["FM_VIDEO_FILE"],env["FM_CAPTIONS_FILE"],env["FM_THUMBNAIL_FILE"]]==["video.mp4","captions.srt","thumbnail.jpg"],"canonical sealed filenames")
    incoming=ROOT/"incoming"
    need({p.name for p in incoming.iterdir()}=={"review.sealed"},"unexpected sealed artifact contents")
    r=extract(day,incoming/"review.sealed",key(),meta.stem,meta,incoming)
    need(sha(read(incoming/"video.mp4",LIMIT))==env["FM_VIDEO_SHA256"],"dispatch video mismatch")
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["seal","verify","dispatch-extract"]);p.add_argument("--day",choices=list(ANCHORS));p.add_argument("--bundle",type=Path);p.add_argument("--sealed",type=Path);a=p.parse_args()
    try:
        if a.mode=="dispatch-extract":r=dispatch_extract()
        elif a.mode=="seal":r=seal(a.day,a.bundle,a.sealed,key())
        else:r=verify(a.day,a.sealed,key())
        print(json.dumps(r,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError,InvalidTag,zipfile.BadZipFile):
        raise SystemExit("Encrypted review transport refused; no release authorized") from None
if __name__=="__main__":main()
