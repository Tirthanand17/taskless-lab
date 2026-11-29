"""Extend known review candidates through the date-bound RC19 registry."""
import json,re
from pathlib import Path
from autopilot import branch1_ops_inventory_rc14 as legacy
from autopilot.branch1_ops_inventory_rc19 import registry as previous_registry
BANK=Path(__file__).resolve().parents[1]/"motion-v2/b1v10/RC22_RESEARCH_BANK.json"
def registry():
    out=previous_registry()
    bank=json.loads(BANK.read_text("utf8"))
    legacy.need(type(bank) is list and 1<=len(bank)<=90,"research bank")
    for t in bank:
        day=t["day"];key=t["id"];fmt=t["format"];aliases=t["aliases"]
        legacy.need(type(day) is str and re.fullmatch(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}",day) and type(key) is str and re.fullmatch("[a-z][a-z0-9_]+",key) and fmt in ("short","long") and type(aliases) is list and aliases and all(type(a) is str and legacy.norm(a) for a in aliases),"registry scope")
        k="fm_"+day.replace("-","")+"_"+key+"_"+fmt
        legacy.need(k not in out,"duplicate episode")
        out[k]=tuple(aliases)
    return out
def scan(youtube,candidates,*,now):
    return legacy.scan(youtube,candidates,now=now,registry=registry())
def require_clear(youtube,meta,schedule,now):
    if meta.get("id") not in registry():return
    r=scan(youtube,[{"episode_id":meta["id"],"title":meta["title"],"publish_at_utc":schedule}],now=now)
    legacy.need(r["rows"][0]["clear"],"live duplicate or occupied slot")
