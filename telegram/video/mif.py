import subprocess, math, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
GOLD=(201,162,39);BONE=(237,231,218);RED=(190,40,44);GRN=(40,160,90);FG=(0,122,61)
C=json.load(open(sys.argv[1]))
_f={}
def F(n,s):
    if (n,s) not in _f:_f[(n,s)]=ImageFont.truetype(f'fonts/{n}.ttf',s)
    return _f[(n,s)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def wrap(d,t,f,maxw):
    if '|' in t:return t.split('|')
    out=[];cur=''
    for w in t.split():
        s=(cur+' '+w).strip()
        if d.textlength(s,font=f)<=maxw:cur=s
        else:out.append(cur);cur=w
    out.append(cur);return out
def sp(d,cx,y,t,f,fill,s):
    ws=[d.textlength(c,font=f) for c in t];x=cx-(sum(ws)+s*(len(t)-1))/2
    for c,w in zip(t,ws):d.text((x,y),c,font=f,fill=fill);x+=w+s
def flag(d,cx,y,w,b=5):
    for i,c in enumerate([FG,(255,255,255),RED,(255,255,255),FG]):d.rectangle([cx-w//2,y+i*b,cx+w//2,y+(i+1)*b-1],fill=c)
def ctext(dd,cx,y,text,font,fill):
    ch=[]
    for c in text:
        if c=='\u0307' and ch: ch[-1][1]=True
        else: ch.append([c,False])
    x=cx-dd.textlength(''.join(c for c,_ in ch),font=font)/2;asc=font.getbbox('x')[1]
    for c,dot in ch:
        w=dd.textlength(c,font=font);dd.text((x,y),c,font=font,fill=fill)
        if dot:
            r=max(3,font.size//14);mx=x+w/2;my=y+asc-r*3;dd.ellipse([mx-r,my-r,mx+r,my+r],fill=fill)
        x+=w
def alpha(im,a):
    a=max(0,min(1,a))
    if a>=1:return im
    r=np.array(im);r[...,3]=(r[...,3]*a).astype(np.uint8);return Image.fromarray(r)
# background
src=Image.open(C['bg']).convert('RGB')
s=H/src.height*1.25;big=src.resize((int(src.width*s),int(src.height*s)),Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
big=ImageEnhance.Color(big).enhance(0.35)
yy,xx=np.mgrid[0:H,0:W];vg=(1-0.75*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.6))**2,0,1))[...,None]
rng=np.random.default_rng(1)
def bg(fr):
    ox=int((big.width-W)/2+120*math.sin(fr/FPS*0.15));oy=int((big.height-H)/2)
    b=np.array(big.crop((ox,oy,ox+W,oy+H)),np.float32)*0.32*vg
    b+=rng.normal(0,2,(H//4,W//4,1)).repeat(4,0).repeat(4,1)
    return Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
def header(c,label,idx,n):
    d=ImageDraw.Draw(c);sp(d,W/2,110,'VAYN SIY',F('corm700',56),GOLD,16)
    d.text((W/2,200),label,font=F('plexmono500',28),fill=(190,185,175),anchor='ma')
    if n:
        for i in range(n):
            x=W/2+(i-(n-1)/2)*44;col=GOLD if i<idx else (90,90,90)
            d.ellipse([x-8,262-8,x+8,262+8],fill=col)
STAMP={'ОТКАЗ':RED,'ПОХИЩЕНА':RED,'5-Й ГОД':RED,'МИФ':RED,'ФАКТ':GRN,'ГИПОТЕЗА':GOLD,'НЕ ДОКАЗАНО':(200,120,40)}
def stamp(word,p):
    col=STAMP[word];f=F('oswald700',150)
    tmp=Image.new('RGBA',(1000,300),(0,0,0,0));d=ImageDraw.Draw(tmp)
    tw=d.textlength(word,font=f);x0=(1000-tw)/2-30
    d.rounded_rectangle([x0,40,x0+tw+60,260],14,outline=col,width=10)
    d.text((500,150),word,font=f,fill=tuple(col),anchor='mm')
    sc=1.6-0.6*ease(p/0.35);tmp=tmp.rotate(-6,resample=Image.BICUBIC)
    tmp=tmp.resize((int(1000*sc),int(300*sc)),Image.BICUBIC)
    return alpha(tmp,ease(p/0.2))
frames=[];thumps=[]
def scene_hook(L,t,dur):
    c=bg(t);header(c,C['label'],0,0);d=ImageDraw.Draw(c)
    y=C.get('hook_y',780)
    for i,(txt,fn,sz,col) in enumerate(L):
        a=ease((t/FPS-i*0.9)/0.4)
        lay=Image.new('RGBA',(W,400),(0,0,0,0));dd=ImageDraw.Draw(lay)
        lines=wrap(dd,txt.replace('\u0307',''),F(fn,sz),920) if '|' not in txt else txt.split('|');lh=int(sz*1.18)
        for j,l in enumerate(lines):ctext(dd,W/2,j*lh,l,F(fn,sz),tuple(col))
        c.alpha_composite(alpha(lay,a),(0,y+int((1-a)*30)));y+=lh*len(lines)+50
    return c
def scene_claim(cl,t,idx,n):
    c=bg(t+idx*200);header(c,C['label'],idx,n);d=ImageDraw.Draw(c);ts=t/FPS
    kk=cl.get('kicker');d.text((W/2,600 if kk else 640),kk or f'{idx:02d} / {n:02d}',font=F('oswald700',84) if kk else F('plexmono500',30),fill=GOLD,anchor='ma')
    f=F('corm700',84);q=cl['claim'];q=q if ('«' in q or cl.get('noquote')) else '«'+q+'»';lines=wrap(d,q,f,940);a=ease(ts/0.4)
    lay=Image.new('RGBA',(W,500),(0,0,0,0));dd=ImageDraw.Draw(lay)
    for j,l in enumerate(lines):dd.text((W/2,j*96),l,font=f,fill=BONE,anchor='ma')
    c.alpha_composite(alpha(lay,a),(0,730))
    yb=730+96*len(lines)
    if ts>1.3 and cl.get('verdict'):
        st=stamp(cl['verdict'],ts-1.3);c.alpha_composite(st,(int(W/2-st.width/2),int(yb+180-st.height/2)))
    if ts>2.0:
        a2=ease((ts-2.0)/0.4);lay=Image.new('RGBA',(W,500),(0,0,0,0));dd=ImageDraw.Draw(lay)
        fe=F('plexsans600',46)
        for j,l in enumerate(wrap(dd,cl['why'],fe,900)):dd.text((W/2,j*60),l,font=fe,fill=(225,220,210),anchor='ma')
        c.alpha_composite(alpha(lay,a2),(0,yb+(380 if cl.get('verdict') else 60)+int((1-a2)*20)))
    return c
def end_card(k):
    c=bg(k+3000);d=ImageDraw.Draw(c)
    lay=Image.new('RGBA',(W,H),(0,0,0,0));dd=ImageDraw.Draw(lay)
    sp(dd,W/2,560,'VAYN SIY',F('corm700',130),GOLD,22);flag(dd,W//2,760,360,6)
    dd.text((W/2,850),C['end_line'],font=F('oswald500',76),fill=BONE,anchor='ma')
    p=1+0.035*math.sin(k/FPS*2*math.pi*1.6);bw,bh=int(560*p),int(120*p)
    dd.rounded_rectangle([W/2-bw/2,1080-bh/2,W/2+bw/2,1080+bh/2],radius=10,fill=GOLD)
    dd.text((W/2,1080),'ПОДПИСЫВАЙСЯ',font=F('oswald700',int(66*p)),fill=(10,18,14),anchor='mm')
    dd.text((W/2,1200),'t.me/vaynsiy  ·  vaynsiy.com',font=F('plexmono500',30),fill=BONE,anchor='ma')
    c.alpha_composite(alpha(lay,k/8));return c
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','silent.mp4'],stdin=subprocess.PIPE)
fr=0
def emit(im):
    global fr;enc.stdin.write(im.convert('RGB').tobytes());fr+=1
def fade(im,k,n):
    if k<6:return Image.blend(Image.new('RGBA',(W,H),(0,0,0,255)),im,k/6)
    if k>n-6:return Image.blend(Image.new('RGBA',(W,H),(0,0,0,255)),im,(n-k)/6)
    return im
n=int(C['hook_s']*FPS)
for k in range(n):emit(fade(scene_hook(C['hook'],k,n),k,n))
N=len(C['claims'])
for i,cl in enumerate(C['claims']):
    n=int(cl.get('s',C['claim_s'])*FPS);thumps.append(fr/FPS+1.3)
    for k in range(n):emit(fade(scene_claim(cl,k,i+1,N),k,n))
n=int(C['outro_s']*FPS)
for k in range(n):emit(fade(scene_hook(C['outro'],k,n),k,n))
for k in range(int(2.4*FPS)):emit(end_card(k))
enc.stdin.close();enc.wait()
dur=fr/FPS
# audio: low drone + thump on each stamp
th='+'.join(['0']+[f"between(t,{x:.2f},{x+0.25:.2f})*sin(2*PI*55*t)*exp(-(t-{x:.2f})*14)*0.9" for x in thumps])
expr=f"0.06*sin(2*PI*55*t)*(0.7+0.3*sin(2*PI*0.1*t))+0.04*sin(2*PI*82.4*t)+{th}"
subprocess.run(['ffmpeg','-v','error','-y','-i','silent.mp4','-f','lavfi','-i',f"aevalsrc='{expr}':s=48000:d={dur:.2f}",
 '-af',f'lowpass=f=400,afade=t=in:d=1,afade=t=out:st={dur-1:.2f}:d=1','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',C['out']],check=True)
print('done',dur,thumps)
