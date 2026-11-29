"""Data-driven result panels, independent of topic-specific render code."""
from PIL import Image,ImageDraw
from animate_results_rc13 import txt,fit,BG,EDGE,MUTED,CYAN,LIME,ORANGE
from replenish_rc22 import D,BANK,load
BANKS={x["id"]:x for x in load(D/BANK)}
def token(x):
    if x is None:return "NULL"
    if type(x) is bool:return "TRUE" if x else "FALSE"
    if isinstance(x,list):return ", ".join(token(a) for a in x) if x else "EMPTY"
    return str(x)
def panel(key,state,v,w,h,age,progress):
    t=BANKS[key];im=Image.new("RGB",(w,h),BG);d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,w-2,h-2),20,fill=BG,outline=EDGE,width=2);txt(d,"RESULT EXPLAINED",26,20,w-52,30,CYAN,True)
    x=v[state-1] if state else "READY";label=t["head"][state-1] if state else "Watch the real test";note=t["notes"][state-1] if state else "The result follows the recorded operation."
    vals=x if isinstance(x,list) and x else [x];vals=[token(a) for a in vals];n=len(vals)
    txt(d,label,26,80,w-52,34,MUTED,True)
    gap=12;tw=min(480,(w-52-gap*(n-1))//n);th=112 if h>=500 else 84;xx=(w-n*tw-(n-1)*gap)//2
    color=LIME if state>=4 else ORANGE if state==1 else CYAN
    for i,s in enumerate(vals):
        u=max(0,min(1,(age-i*2+1)/6))
        if u<=0:continue
        a=xx+i*(tw+gap);b=130+round(12*(1-u)**2)
        focus=age>=12 and h>=500 and int((age-12)//45)%n==i
        d.rounded_rectangle((a,b,a+tw,b+th),14,fill="#31566B" if focus else "#24485F",outline=color,width=4 if focus else 2)
        d.text((a+tw/2,b+th/2),s,font=fit(d,s,tw-18,52 if h>=500 else 42,True),fill=color,anchor="mm")
    txt(d,note,26,h-83,w-52,30 if h>=500 else 26,MUTED)
    d.rounded_rectangle((26,h-14,w-26,h-7),3,fill=EDGE);d.rounded_rectangle((26,h-14,26+max(1,round((w-52)*progress)),h-7),3,fill=LIME)
    return im
