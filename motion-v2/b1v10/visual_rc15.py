"""RC15 result panels for the three new local software experiments."""
from visual_rc13p2 import panel as old_panel
from animate_results_rc13 import txt,fit,BG,EDGE,INK,MUTED,CYAN,LIME,ORANGE
from PIL import Image,ImageDraw
from production_review_rc6 import need
KEYS={"zip_mismatch","sum_empty","dict_none"}
def groups(key,s,v):
    if s==0:return [("Watch the real test",["READY"],"neutral")],"The result follows the recorded operation."
    x=v[s-1]
    if key=="zip_mismatch":
        pairs=lambda vals:[f"{a}:{b}" for a,b in vals]
        if s==1:return [("Paired items",pairs(x),"warn")],"The third item has no partner."
        if s==2:return [("Values",x[0],"neutral"),("Labels",x[1],"neutral")],"Three values, but only two labels."
        if s==3:return [("Default pairs",[x],"warn")],"The shorter list determines the length."
        if s==4:return [("Strict mode",[x],"warn")],"Consuming strict zip detects the mismatch."
        if s==5:return [("Matched lengths",pairs(x),"good")],"Three pairs after adding the missing label."
        return [("Original lengths match?",["YES" if x else "NO"],"warn")],"Use strict mode when equal lengths are expected."
    if key=="sum_empty":
        if s==1:return [("SUM on empty result",["NULL" if x is None else x],"warn")],"No input rows is not a numeric zero."
        if s==2:return [("Normal SUM",[x],"good")],"The two stored values add to thirty."
        if s==3:return [("Rows matching filter",[x],"warn")],"The filter matches no rows."
        if s==4:return [("COALESCE(SUM, 0)",[x],"good")],"Use zero only if that meaning is intended."
        if s==5:return [("SUM / COALESCE / TOTAL",["NULL" if a is None else a for a in x],"good")],"SQLite TOTAL returns floating point zero."
        return [("Empty SUM is NULL",["YES" if x else "NO"],"neutral")],"Do not hide missing data unintentionally."
    if key=="dict_none":
        if s==1:return [("Present / missing lookups",["None" if a is None else a for a in x],"warn")],"Both default lookups return None."
        if s==2:return [("Stored keys",x,"neutral")],"Only the present key exists."
        if s==3:return [("Default results equal?",["YES" if x else "NO"],"warn")],"The value alone cannot reveal existence."
        if s==4:return [("Present key exists?",["YES" if x else "NO"],"good")],"Check membership with the in operator."
        if s==5:return [("Present / missing",["YES" if a else "NO" for a in x],"good")],"Membership distinguishes the two cases."
        return [("Stored None with default",["None" if x is None else x],"neutral")],"A default only applies to missing keys."
    raise ValueError("unregistered topic")
def panel(key,state,v,w,h,age,progress):
    if key not in KEYS:return old_panel(key,state,v,w,h,age,progress)
    im=Image.new("RGB",(w,h),BG);d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w-2,h-2),20,fill=BG,outline=EDGE,width=2)
    txt(d,"RESULT EXPLAINED",26,20,w-52,30,CYAN,True)
    g,note=groups(key,state,v)
    for j,(label,tokens,kind) in enumerate(g):
        y=(82 if len(g)==1 else 62)+j*(155 if h>=500 else 130)
        txt(d,label,26,y,w-52,32,MUTED,True)
        count=len(tokens);need(1<=count<=5,"token count")
        gap=12;tw=min(360,(w-52-gap*(count-1))//count);th=100 if h>=500 else 70
        x=(w-count*tw-(count-1)*gap)//2
        for i,token in enumerate(tokens):
            u=max(0,min(1,(age-i*2+1)/6))
            if u<=0:continue
            a=x+i*(tw+gap);b=y+42+round(12*(1-u)**2)
            color=ORANGE if kind=="warn" else LIME if kind=="good" else CYAN
            focus=age>=12 and h>=500 and int((age-12)//45)%count==i
            d.rounded_rectangle((a,b,a+tw,b+th),14,fill="#31566B" if focus else "#24485F",outline=color,width=4 if focus else 2)
            f=fit(d,str(token),tw-18,52 if h>=500 else 42,True);d.text((a+tw/2,b+th/2),str(token),font=f,fill=color,anchor="mm")
    txt(d,note,26,h-58,w-52,33 if h>=500 else 29,MUTED)
    d.rounded_rectangle((26,h-14,w-26,h-7),3,fill=EDGE)
    d.rounded_rectangle((26,h-14,26+max(1,round((w-52)*progress)),h-7),3,fill=LIME)
    return im
