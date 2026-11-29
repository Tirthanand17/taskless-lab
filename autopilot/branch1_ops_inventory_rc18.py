"""Extend the owner scan to the exact six RC16/17 review candidates."""
from autopilot import branch1_ops_inventory_rc14 as legacy
from datetime import datetime
TOPICS={
 **legacy.TOPICS,
 "fm_20261202_zip_mismatch_short":("zip strict","zip truncation","zip silently","zip shortest","zip unequal"),
 "fm_20261202_sum_empty_long":("sum null","sql sum","sqlite total","empty sum"),
 "fm_20261202_dict_none_short":("dict get","missing key","dict none","dictionary get"),
 "fm_20261203_all_empty_short":("all empty","empty iterable","vacuous truth","all returns true"),
 "fm_20261203_left_join_filter_long":("left join where","left join filter","outer join filter","left join on","left join loses"),
 "fm_20261203_list_shared_rows_short":("list multiplication","nested list alias","list repetition","shared rows"),
}
def scan(youtube,candidates,*,now):
    return legacy.scan(youtube,candidates,now=now,registry=TOPICS)
def require_clear(youtube,meta,schedule,now):
    if meta.get("id") not in TOPICS:return
    result=scan(youtube,[{"episode_id":meta["id"],"title":meta["title"],"publish_at_utc":schedule}],now=now)
    legacy.need(result["rows"][0]["clear"],"live duplicate or occupied slot")
