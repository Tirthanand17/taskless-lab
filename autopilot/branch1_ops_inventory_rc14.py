"""Owner-authorized read-only upload inventory for the RC14 release handoff."""
from datetime import datetime,timezone
import re
from autopilot.core import CHANNEL_ID
from autopilot.branch1_owner_schedule_readonly_v6 import _external,_verified_upload_ids,_instant,PLAYLIST_ID
TOPICS={
"fm_20261201_counter_difference_short":("counter subtraction","counter subtract","negative counts","collections counter"),
"fm_20261201_union_duplicates_long":("union all","sql union","union duplicate","compound select"),
"fm_20261201_partition_text_short":("str partition","partition separator","first separator","string partition","python partition"),
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def norm(s):return " ".join(re.findall(r"[a-z0-9]+",s.casefold()))
def matching(title,other,aliases):
    a,b=norm(title),norm(other);x,y=set(a.split()),set(b.split())
    return a==b or any(" "+norm(k)+" " in " "+b+" " for k in aliases) or (len(x&y)>=5 and len(x&y)/max(1,len(x|y))>=.65)
def scan(youtube,candidates,*,now,registry=TOPICS):
    need(isinstance(now,datetime) and now.tzinfo is not None,"clock required")
    need(1<=len(candidates)<=3 and len({x["episode_id"] for x in candidates})==len(candidates),"candidate count")
    for c in candidates:
        need(c["episode_id"] in registry and type(c["title"]) is str and 1<=len(c["title"])<=100,"candidate scope")
        need(_instant(c["publish_at_utc"])>now,"expired slot")
    owner=_external(lambda:youtube.channels().list(part="id,contentDetails",mine=True,maxResults=50).execute(),"owner channel unavailable")
    items=owner.get("items")
    need(type(items) is list and len(items)==1 and items[0].get("id")==CHANNEL_ID,"wrong owner channel")
    uploads=items[0].get("contentDetails",{}).get("relatedPlaylists",{}).get("uploads")
    need(type(uploads) is str and PLAYLIST_ID.fullmatch(uploads),"uploads playlist unavailable")
    ids=_verified_upload_ids(youtube,uploads);states={};ordered=sorted(ids)
    for i in range(0,len(ordered),50):
        subset=ordered[i:i+50]
        r=_external(lambda:youtube.videos().list(part="id,snippet,status",id=",".join(subset)).execute(),"owner video status unavailable")
        got=r.get("items");need(type(got) is list and len(got)==len(subset),"incomplete video status")
        for v in got:
            k=v.get("id");s=v.get("snippet",{});st=v.get("status",{})
            need(k in subset and k not in states and s.get("channelId")==CHANNEL_ID,"video identity")
            need(type(s.get("title")) is str and st.get("privacyStatus") in ("public","unlisted","private"),"invalid video state")
            when=st.get("publishAt");when=_instant(when) if when is not None else None
            states[k]=(s["title"],st["privacyStatus"],when)
    need(set(states)==ids,"unresolved video inventory")
    out=[]
    for c in candidates:
        due=_instant(c["publish_at_utc"]).replace(second=0,microsecond=0)
        dup=sum(matching(c["title"],t,registry[c["episode_id"]]) for t,_,_ in states.values())
        occ=sum(p=="private" and w is not None and w.replace(second=0,microsecond=0)==due for _,p,w in states.values())
        out.append({"episode_id":c["episode_id"],"title_matches":dup,"occupied_slot_count":occ,"clear":dup==0 and occ==0})
    return {"schema":"FLOWMINUTE_RC14_OWNER_INVENTORY_V1","channel_id":CHANNEL_ID,"checked_at_utc":now.astimezone(timezone.utc).isoformat(),"owner_uploads_pagination_exhausted":True,"uploads_scanned":len(ids),"rows":out,"no_youtube_mutations":True,"release_authorized":False}
def require_clear(youtube,meta,schedule,now):
    if meta.get("id") not in TOPICS:return
    r=scan(youtube,[{"episode_id":meta["id"],"title":meta["title"],"publish_at_utc":schedule}],now=now)
    need(r["rows"][0]["clear"],"live duplicate or occupied slot")
