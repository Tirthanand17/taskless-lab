"""Explicit scene-only revision for the failed RC14 SUM narration. Keeps source bank immutable."""
import argparse,copy,shutil
from pathlib import Path
from production_review_rc6 import exact,sha,need
from run_headless_rc15 import selected,render_check,load,D
from run_daily_rc10 import spec,save
from replenish_rc14 import steps
SCRIPT=[
"This total disappeared.",
"Our local table contains two numbers. Adding them gives thirty. Reports often filter data before calculating a total. For example, a store might look for transactions that match a particular condition. Sometimes the filter matches no records. Look at the table and the result before the filter changes.",
"When no records match, there is nothing to add. The aggregate returns a missing value, not the number zero. The missing result can tell you something important about your data. It does not mean that the records added up to zero. Look at the actual count of matching rows.",
"If you want a numeric zero, use the coalesce function around the aggregate, as shown here. It returns the first value that is not missing. The total function in this database offers another option. Both can supply a zero for an empty result, although the total function returns a floating point value.",
"Compare the three results. The first is missing, the second is an integer zero, and the third is a floating point zero. The queries use the same table and the same empty filter. Only the calculation changes. That is why the result can change without any change in the source data.",
"Think about what the report should mean. When you expect data and no rows arrive, a missing result can help you catch the problem. When an empty group should count as zero, a default can make the report clearer. Make that choice deliberately. Do not hide missing information just to make a report look tidy."
]
def prepare(source,anchor,rejected,out):
    r,rows=selected(source,anchor);row=next(x for x in rows if x["topic"]=="sum_empty")
    old=source/"sum_empty";n=load(rejected)
    need(n["spec_sha256"]==row["spec_sha256"] and n["all_exact_token_matches"] is False and n["release_authorized"] is False,"rejection identity")
    t=copy.deepcopy(load(old/"topic.json"))
    for scene,line in zip(t["scenes"],SCRIPT):scene[2]=line
    need(steps(t)==row["experiment"],"fixture changed")
    out.mkdir(parents=True,exist_ok=False);save(out/"topic.json",t);save(out/"narration_spec.json",spec(t));shutil.copyfile(old/"experiment.json",out/"experiment.json")
    save(out/"REVISION_QA.json",{"day":r["day"],"topic":"sum_empty","selection_sha256":sha(anchor),"source_sha256":sha(Path(__file__)),"rejected_narration_sha256":sha(rejected),"topic_sha256":sha(out/"topic.json"),"spec_sha256":sha(out/"narration_spec.json"),"experiment_sha256":sha(out/"experiment.json"),"original_topic_sha256":row["topic_sha256"],"original_spec_sha256":row["spec_sha256"],"release_authorized":False})
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("source","anchor","rejected","out"):p.add_argument("--"+k,required=True,type=Path)
    a=p.parse_args();prepare(a.source,a.anchor,a.rejected,a.out)
