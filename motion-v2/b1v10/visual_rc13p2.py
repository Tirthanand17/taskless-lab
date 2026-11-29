"""Reusable native result-panel motion for all six reviewed bounded operations."""
from PIL import Image,ImageDraw
from animate_results_rc13 import panel as prior_panel,txt,fit,KEYS,BG,EDGE,INK,MUTED,CYAN,LIME,ORANGE
from production_review_rc6 import need
def groups_for(key,state,v):
    if state==0:return [("Watch the actual operation",["READY"],"neutral")],"Results appear after the recorded action."
    x=v[state-1]
    if key=="union_duplicates":
        if state==1:return [("UNION result",x,"warn")],"The repeated value appears once."
        if state==2:return [("Source A",x[0],"neutral"),("Source B",x[1],"neutral")],"Both sources contain a separate A entry."
        if state==3:return [("Distinct rows",[x],"warn")],"Duplicates are removed from the output."
        if state==4:return [("UNION ALL result",x,"good")],"Every result row is retained."
        if state==5:return [("UNION",[x[0]],"warn"),("UNION ALL",[x[1]],"good")],"Choose based on the meaning of the data."
        return [("Result lists equal?",["YES" if x else "NO"],"warn")],"Unique labels and events are different."
    if key=="counter_difference":
        if state==1:return [("Subtraction result",[str(x)],"warn")],"Negative counts are omitted by the operator."
        if state==2:return [("Original / removed",x,"neutral")],"The removed count is larger."
        if state==3:return [("Positive keys",x or ["EMPTY"],"warn")],"No positive result survives."
        if state==4:return [("Subtract method",[str(x)],"good")],"The negative count is retained."
        if state==5:return [("Operator",[str(x[0])],"warn"),("Method",[str(x[1])],"good")],"Same inputs, different results."
        return [("Negative retained?",["YES" if x else "NO"],"good")],"Choose the operation for your goal."
    if key=="partition_text":
        if state==1:return [("Split result",x,"warn")],"Every separator creates a split."
        if state==2:return [("Original string",[x],"neutral")],"The string has repeated separators."
        if state==3:return [("Separator count",[x],"neutral")],"There are multiple matches."
        if state==4:return [("Partition result",x,"good")],"Only the first separator divides the string."
        if state==5:return [("Remainder",[x],"good")],"The rest stays together."
        return [("No match",[str(x[0]),"EMPTY","EMPTY"],"neutral")],"Partition always returns three parts."
    raise ValueError("unsupported topic")
def panel(key,state,v,w,h,age,progress):
    if key in KEYS:return prior_panel(key,state,v,w,h,age,progress)
    im=Image.new("RGB",(w,h),BG);d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w-2,h-2),20,fill=BG,outline=EDGE,width=2)
    txt(d,"RESULT EXPLAINED",26,20,w-52,30,CYAN,True)
    groups,note=groups_for(key,state,v)
    for j,(label,tokens,kind) in enumerate(groups):
        y=(82 if len(groups)==1 else 62)+j*(155 if h>=500 else 130)
        txt(d,label,26,y,w-52,32,MUTED,True)
        count=len(tokens);need(1<=count<=5,"token count")
        gap=12;tw=min(270,(w-52-gap*(count-1))//count);th=100 if h>=500 else 70
        x=(w-count*tw-(count-1)*gap)//2
        for i,token in enumerate(tokens):
            u=max(0,min(1,(age-i*2+1)/6))
            if u<=0:continue
            a=x+i*(tw+gap);b=y+42+round(12*(1-u)**2)
            color=ORANGE if kind=="warn" else LIME if kind=="good" else CYAN
            # Slow alternating emphasis during longer reading holds, no fake new data.
            focused=(age>=12 and h>=500 and int((age-12)//45)%count==i)
            d.rounded_rectangle((a,b,a+tw,b+th),14,fill="#31566B" if focused else "#24485F",outline=color,width=4 if focused else 2)
            text=str(token);f=fit(d,text,tw-18,52 if h>=500 else 42,True);d.text((a+tw/2,b+th/2),text,font=f,fill=color,anchor="mm")
    txt(d,note,26,h-58,w-52,33 if h>=500 else 29,MUTED)
    d.rounded_rectangle((26,h-14,w-26,h-7),3,fill=EDGE)
    d.rounded_rectangle((26,h-14,26+max(1,round((w-52)*progress)),h-7),3,fill=LIME)
    return im
