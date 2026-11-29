"""Animated result panels for RC17 experiments."""
from PIL import Image,ImageDraw
from animate_results_rc13 import txt,fit,BG,EDGE,MUTED,CYAN,LIME,ORANGE
from production_review_rc6 import need
def groups(key,s,v):
    if s==0:return [("Watch the real test",["READY"],"neutral")],"The result follows the recorded operation."
    x=v[s-1];ans=lambda a:"TRUE" if a else "FALSE"
    if key=="all_empty":
        return [
          ([("all([])",[ans(x)],"warn")],"An empty iterable passes."),
          ([("Input length",[x],"neutral")],"There are no values."),
          ([("Any failing value?",[ans(x)],"warn")],"No value fails the test."),
          ([("Require input",[ans(x)],"good")],"Check for data before all()."),
          ([("Empty / valid",[ans(a) for a in x] if isinstance(x,list) else [],"good")],"Empty fails; valid data passes."),
          ([("Invalid input",[ans(x)],"good")],"Check both conditions.")][s-1]
    if key=="left_join_filter":
        if s==5:return [("WHERE",x[0],"warn"),("ON",x[1],"good")],"The ON condition preserves B."
        return [
          ([("WHERE result",x,"warn")],"The unmatched customer disappears."),
          ([("Customers",x,"neutral")],"Both customers exist."),
          ([("Matching order",x,"neutral")],"Only A has a matching order."),
          ([("ON result",x,"good")],"Both customers remain."),
          None,
          ([("B preserved?",[ans(x)],"good")],"Choose the condition for your goal.")][s-1]
    if key=="list_shared_rows":
        if s in (1,2,4,5):return [("Grid rows",[str(a) for a in x],"warn" if s==1 else "good" if s==5 else "neutral")],{1:"Both rows changed.",2:"Before the edit.",4:"Create separate inner lists.",5:"Only the first row changes."}[s]
        return [("Same object?",[ans(x)],"warn" if s==3 else "good")],"Shared reference." if s==3 else "Separate mutable rows."
    raise ValueError("unknown topic")
def panel(key,state,v,w,h,age,progress):
    im=Image.new("RGB",(w,h),BG);d=ImageDraw.Draw(im);d.rounded_rectangle((1,1,w-2,h-2),20,fill=BG,outline=EDGE,width=2)
    txt(d,"RESULT EXPLAINED",26,20,w-52,30,CYAN,True);g,note=groups(key,state,v)
    for j,(label,tokens,kind) in enumerate(g):
        y=(82 if len(g)==1 else 62)+j*(155 if h>=500 else 130)
        txt(d,label,26,y,w-52,32,MUTED,True)
        n=len(tokens);need(1<=n<=5,"tokens");gap=12;tw=min(360,(w-52-gap*(n-1))//n);th=100 if h>=500 else 70;x=(w-n*tw-(n-1)*gap)//2
        for i,token in enumerate(tokens):
            u=max(0,min(1,(age-i*2+1)/6))
            if u<=0:continue
            a=x+i*(tw+gap);b=y+42+round(12*(1-u)**2);color=ORANGE if kind=="warn" else LIME if kind=="good" else CYAN
            focus=age>=12 and h>=500 and int((age-12)//45)%n==i
            d.rounded_rectangle((a,b,a+tw,b+th),14,fill="#31566B" if focus else "#24485F",outline=color,width=4 if focus else 2)
            d.text((a+tw/2,b+th/2),str(token),font=fit(d,str(token),tw-18,52 if h>=500 else 42,True),fill=color,anchor="mm")
    txt(d,note,26,h-58,w-52,33 if h>=500 else 29,MUTED)
    d.rounded_rectangle((26,h-14,w-26,h-7),3,fill=EDGE);d.rounded_rectangle((26,h-14,26+max(1,round((w-52)*progress)),h-7),3,fill=LIME)
    return im
