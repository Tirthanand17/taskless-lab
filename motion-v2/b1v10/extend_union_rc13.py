"""Extend the selected December 1 UNION lesson without altering the selection receipt."""
import argparse,copy,json
from pathlib import Path
from production_review_rc6 import sha,exact,need
from run_daily_rc10 import spec,save
from select_topics_rc12 import steps,load
D=Path(__file__).resolve().parent
SCRIPT=[
"Where did that extra record go?",
"Imagine a report that combines activity from separate sources. We have a small local database with a pair of tables. Each contains a pair of entries. The same value appears in both tables. For this example, each entry represents a separate event, even when the displayed value happens to be identical.",
"The first query uses union. This operation combines the result rows and removes duplicates. Look at the repeated value. It appears just once in the result. That is useful when you need a list of distinct values, but it can hide events when the result contains only a label. The database is following the instruction we gave it.",
"Now use union all, as shown in the recording. This operation retains the rows from both queries. It does not perform duplicate removal. The repeated value appears again, because both source rows are included. Notice that we are using the same source data. Only the operation has changed.",
"Compare the results carefully. The distinct list has fewer rows than the full list. We can check this by counting the output of each query. The count alone tells us there is a difference, but inspecting the actual values also shows which value was repeated.",
"Think about what your report is supposed to represent. For a list of unique labels, removing duplicate values can be correct. For an event log, preserving every event may be essential. Include a suitable identifier when you need to distinguish individual events. Choose the operation based on the meaning of the data, rather than assuming that repeated values are mistakes."
]
def prepare(source,out):
    r=load(source/"SELECTION_QA.json");exact(source/"SELECTION_QA.json",sha(D/"RC12_1201_SELECTION_QA.json"))
    row=next(x for x in r["selected"] if x["topic"]=="union_duplicates")
    original=source/"union_duplicates";exact(original/"topic.json",row["topic_sha256"]);exact(original/"narration_spec.json",row["spec_sha256"]);exact(original/"experiment.json",row["experiment_sha256"])
    old=load(original/"topic.json");new=copy.deepcopy(old)
    for s,line in zip(new["scenes"],SCRIPT):s[2]=line
    need(steps(old)==steps(new)==row["experiment"],"experiment changed")
    out.mkdir(parents=True,exist_ok=False)
    save(out/"topic.json",new);save(out/"narration_spec.json",spec(new));save(out/"experiment.json",steps(new))
    save(out/"EXTENDED_LESSON_QA.json",{"day":r["day"],"topic":row["topic"],"selection_sha256":sha(source/"SELECTION_QA.json"),"original_topic_sha256":row["topic_sha256"],"original_spec_sha256":row["spec_sha256"],"topic_sha256":sha(out/"topic.json"),"spec_sha256":sha(out/"narration_spec.json"),"experiment_sha256":sha(out/"experiment.json"),"script_source_sha256":sha(Path(__file__)),"word_count":sum(len(s.split()) for s in SCRIPT),"release_authorized":False})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();prepare(a.source,a.out)
