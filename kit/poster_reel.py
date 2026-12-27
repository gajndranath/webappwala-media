"""Poster-style WebAppWala reel, made locally: no paid credits.
  python3 kit/poster_reel.py config.json --sheet sheet.png     look first
  python3 kit/poster_reel.py config.json out.mp4
Needs the Kokoro voice in $KOKORO_DIR (default /home/claude/tts), made by the webappwala-reels skill's setup.sh.
Config: {"title":"gym-january","voice":"hm_psi","speed":1.05,"scenes":[{"say":"Devanagari line","words":"Roman *key* words","prop":"dumbbell","bg":"light|dark|blue","shape":"circle|square|bar","layout":"top|bottom","ghost":"JANUARY"}],"cta_say":"...","cta":"DM karo: DEMO"}
"words" is what the screen shows, in the order it is spoken; *stars* mark the big word. Props: see kit/props."""
import sys,json,os,io,subprocess,hashlib,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
H=os.path.dirname(os.path.abspath(__file__));C=json.load(open(sys.argv[1]));W,Ht,FPS,SR=1080,1920,30,48000
BL,BD,K,WH=(85,112,255),(43,75,255),(10,10,10),(255,255,255)
PAL={'light':dict(bg=(240,241,246),ink=K,key=BD,shape=BL,ghost=(223,226,238)),'dark':dict(bg=K,ink=WH,key=BL,shape=BD,ghost=(26,27,36)),'blue':dict(bg=BD,ink=WH,key=WH,shape=K,ghost=(62,92,255))}
rng=np.random.default_rng(int(hashlib.md5(C.get('title','x').encode()).hexdigest()[:8],16))
FC={}
def font(w,s):
    if w not in FC:
        f=TTFont(f'{H}/geist-{w}.woff2');f.flavor=None;b=io.BytesIO();f.save(b);FC[w]=b.getvalue()
    return ImageFont.truetype(io.BytesIO(FC[w]),int(s))
ease=lambda x:1-(1-min(max(x,0),1))**4
def pm(im): a=np.array(im.convert('RGBA'));al=a[...,3:].astype('uint16');a[...,:3]=(a[...,:3]*al//255).astype('uint8');return a
def blit(fr,src,cx,cy,s=1,rot=0,al=1.):            # src premultiplied RGBA, centred on cx,cy
    if al<=0 or s<=0:return
    h,w=src.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),rot,s);r=int(np.hypot(w,h)*s/2)+2 if rot else 0
    hw,hh=(r,r) if rot else (int(w*s/2)+2,int(h*s/2)+2);x0,y0,x1,y1=max(int(cx-hw),0),max(int(cy-hh),0),min(int(cx+hw)+1,W),min(int(cy+hh)+1,Ht)
    if x1<=x0 or y1<=y0:return
    M[0,2]+=cx-w/2-x0;M[1,2]+=cy-h/2-y0;o=cv2.warpAffine(src,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR)
    if al<1:o=cv2.convertScaleAbs(o,alpha=al)
    a=cv2.cvtColor(255-o[...,3],cv2.COLOR_GRAY2BGR);R=fr[y0:y1,x0:x1];fr[y0:y1,x0:x1]=cv2.add(cv2.multiply(R,a,scale=1/255),o[...,:3])
def text(t,w,s,c,mx=None,tr=-.035):
    f=font(w,s);wd=lambda f,s:sum(f.getlength(ch) for ch in t)+s*tr*(len(t)-1)
    if mx and wd(f,s)>mx:s=s*mx/wd(f,s);f=font(w,s)
    n=wd(f,s);im=Image.new('RGBA',(int(n+s*.3),int(s*1.5)));d=ImageDraw.Draw(im);x=s*.12
    for ch in t:d.text((x,s*.12),ch,font=f,fill=c);x+=f.getlength(ch)+s*tr
    return pm(im),n,s
# ---------- voice and word times ----------
def voice():
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    D=os.environ.get('KOKORO_DIR','/home/claude/tts');k=Kokoro(f'{D}/kokoro-v1.0.onnx',f'{D}/voices-v1.0.bin');o=[]
    for l in [s['say'] for s in C['scenes']]+[C.get('cta_say','फ्री डेमो चाहिए? डी एम करो, डेमो।')]:
        a,_=k.create(l,voice=C.get('voice','hm_psi'),speed=C.get('speed',1.05),lang='hi');n=np.where(abs(a)>.01)[0];o.append(resample_poly(a[max(n[0]-300,0):n[-1]+1200],2,1)/abs(a).max()*.85)
    return o
def times(a,ws):                                    # share voiced time by word length, so pauses stay empty
    h=480;e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a)-h,h)]);v=np.convolve((e>.1*e.max()).astype(float),np.ones(5),'same')>0;c=np.cumsum(v)/max(v.sum(),1)
    q=np.array([len(w.strip('*,.!?'))+1.5 for w in ws]);st=np.concatenate([[0],np.cumsum(q)[:-1]])/q.sum();return [float(np.searchsorted(c,s+1e-6)*h/SR) for s in st]
V=voice();t=.1;S=[]
for a in V:S.append((t,len(a)/SR));t+=len(a)/SR+.2
END=t+1.1;CUT=[0]+[s-.1 for s,_ in S[1:]]+[END]
# ---------- scenes ----------
yy=np.linspace(1.03,.93,Ht)[:,None,None];grain=rng.normal(size=(Ht,W,1))*2.2
def base(c):return np.clip(np.ones((Ht,W,3))*np.array(c)*yy+grain,0,255).astype('uint8')
def shape(k,c,s=720):
    im=Image.new('RGBA',(s*2,s*2));d=ImageDraw.Draw(im)
    if k=='circle':d.ellipse((4,4,2*s-4,2*s-4),fill=c)
    elif k=='square':d.rectangle((s*.2,s*.2,s*1.8,s*1.8),fill=c)
    else:d.rectangle((s*.62,0,s*1.38,2*s),fill=c)
    return pm(im.resize((s,s),Image.LANCZOS))
SC=[]
for i,s in enumerate(C['scenes']):
    p=PAL[s.get('bg','light')];ws=s['words'].split();tm=times(V[i],ws);bot=s.get('layout','top')=='bottom'
    # lines: small words together, the big word on its own line
    L=[[]]
    for w,x in zip(ws,tm):
        big=w.startswith('*');g=text(w.replace('*',''),700 if big else 600,215 if big else 112,p['key'] if big else p['ink'],930)
        if big or (L[-1] and (L[-1][-1]['big'] or sum(q['n']+30 for q in L[-1])+g[1]>930)):L.append([])
        L[-1].append(dict(im=g[0],n=g[1],s=g[2],t=S[i][0]+x,big=big))
    L=[l for l in L if l];hs=[max(q['s'] for q in l)*(1.16 if l[0]['big'] else 1.06) for l in L];tot=sum(hs);y=(1470-tot if bot else 270)
    for l,h in zip(L,hs):
        x=75
        for q in l:q['x']=x+q['im'].shape[1]/2-q['s']*.12;q['y']=y+q['im'].shape[0]/2;x+=q['n']+q['s']*.26
        y+=h
    lo,hi=(262,1470-tot-45) if bot else (270+tot+55,1500)
    im=Image.open(f"{H}/props/{s['prop']}.png").convert('RGBA');im=im.crop(im.getbbox());k=min(860/im.width,(hi-lo)/im.height);im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    pad=Image.new('RGBA',(im.width+160,im.height+160));pad.paste(im,(80,80));sh=np.array(pad.getchannel('A').resize((pad.width//4,pad.height//4)));sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),9),pad.size);sd=np.zeros((*sh.shape,4),'uint8');sd[...,3]=(sh*.42).astype('uint8')
    oy=(lo+hi)/2
    b=base(p['bg']);
    if s.get('ghost'):
        g=text(s['ghost'],700,430,p['ghost'],1000)[0];blit(b,g,W/2,oy+(330 if not bot else -250))
    d=text('webappwala',600,40,p['ink'],None,-.045);blit(b,d[0],75+d[0].shape[1]/2-5,170);cv2.rectangle(b,(int(79+d[1]),182),(int(97+d[1]),187),BL if s.get('bg')!='blue' else WH,-1)
    cv2.line(b,(75,222),(1005,222),tuple(int(x) for x in np.array(p['ink'])*.25+np.array(p['bg'])*.75),2)
    SC.append(dict(b=b,sh=shape(s.get('shape','circle'),p['shape']),im=pm(pad),sd=sd,L=L,oy=oy))
E0=base(K);lw=text('W',700,520,WH);y1=text('You imagine.',600,104,WH);y2=text('We build.',600,104,WH);ct=text(C.get('cta','DM karo: DEMO'),700,92,WH,760);fr_=text(C.get('cta_small','Free demo ke liye'),500,60,(160,160,160));pl=text('Greater Noida  |  Noida  |  Online',500,42,(150,150,150))
def pill(w,h):im=Image.new('RGBA',(w*2,h*2));ImageDraw.Draw(im).rounded_rectangle((0,0,w*2-1,h*2-1),h,fill=BD);return pm(im.resize((w,h),Image.LANCZOS))
PI=pill(int(ct[1]+150),190)
def left(f,g,y,t,a,x=75):p=ease((t-a)/.45);blit(f,g[0],x+g[0].shape[1]/2-g[2]*.12,y+(1-p)*50,1,0,p)
def frame(t):
    i=max(k for k in range(len(CUT)-1) if t>=CUT[k]-1e-6);u=t-CUT[i];p=ease(u/.5)
    if i<len(SC):
        s=SC[i];f=s['b'].copy();d=1 if i%2 else -1;drift=u*8
        blit(f,s['sh'],W/2+d*(90-drift),s['oy'],(.55+.45*p)*(1+.02*u),(-14*(1-p))*d if C['scenes'][i].get('shape')!='circle' else 0,min(1,p*1.5))
        x=W/2+d*(1-p)*520-d*drift*.6;sc=(.8+.2*p)*(1+.018*u);r=d*(1-p)*16+d*.7*np.sin(u*1.3)
        blit(f,s['sd'],x+22,s['oy']+46,sc,r,p);blit(f,s['im'],x,s['oy'],sc,r,min(1,p*2))
        for l in s['L']:
            for q in l:
                e=ease((t-q['t']+.04)/(.26 if q['big'] else .2));blit(f,q['im'],q['x'],q['y']+(1-e)*38,1.25-.25*e if q['big'] else 1,0,e)
    else:
        f=E0.copy();e=ease(u/.45);blit(f,lw[0],330,560,1.2-.2*e,0,e)
        if u<.5 or int(u*2.4)%2==0:q=ease((u-.15)/.3);cv2.rectangle(f,(590,706),(590+int(230*q),768),BL,-1)
        D=S[-1][1];left(f,y1,960,u,.2);left(f,y2,1070,u,.35);left(f,fr_,1195,u,.1*D);e=ease((u-.45*D)/.4);z=1+.03*np.sin(max(0,u-.45*D-.4)*5);blit(f,PI,75+PI.shape[1]/2,1350,(.7+.3*e)*z,0,e);blit(f,ct[0],75+PI.shape[1]/2,1362,(.7+.3*e)*z,0,e);left(f,pl,1510,u,.7*D)
    if i and u<.2:z=1.09-.09*ease(u/.2);f=cv2.warpAffine(f,cv2.getRotationMatrix2D((W/2,Ht/2),0,z),(W,Ht))
    return f
# ---------- sound ----------
def sound(path):
    import soundfile as sf
    from scipy.signal import butter,sosfilt
    N=int(END*SR);vo,mu,fx=np.zeros(N),np.zeros(N),np.zeros(N)
    def put(b,at,x,g):n=max(int(at*SR),0);m=min(len(x),N-n);b[n:n+max(m,0)]+=x[:max(m,0)]*g
    def env(d,r,a=.003):u=np.arange(int(d*SR))/SR;return u,np.minimum(1,u/a)*np.exp(-u/r)
    for (a,_),v in zip(S,V):put(vo,a,v,1)
    root=float(rng.choice([196,207.65,220,233.1]));bpm=float(rng.choice([104,110,116]));b=60/bpm;sc=[1,1.189,1.335,1.498,1.782,2];pat=rng.integers(0,6,16)
    u,e=env(.4,.09);kick=np.sin(2*np.pi*(48*u+9*(1-np.exp(-u/.03))))*e
    for i in range(int((END-.8)/b*2)):
        at=i*b/2
        if i%2==0:put(mu,at,kick,.34)
        else:u,e=env(.06,.012);put(mu,at,rng.normal(size=len(u))*e,.05)
        u,e=env(.5,.13);f=root*sc[pat[i%16]];put(mu,at,(np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*e,.055)
        if i%8==0:u,e=env(4*b,1.4,.05);[put(mu,at,np.sin(2*np.pi*root*r/2*u)*e,.05) for r in(1,1.189 if i%16 else 1.335,1.498)]
    def whoosh(at,g,d=.4):
        n=int(d*SR);x=rng.normal(size=n);o=np.zeros(n);u=np.linspace(0,1,n)
        for lo,hi,c in((300,900,.35),(900,2500,.65),(2500,6000,.85)):o+=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)*np.exp(-((u-c)/.16)**2)
        put(fx,at,o*np.sin(np.pi*u)**.7,g)
    for c in CUT[1:-1]:whoosh(c-.28,.38);put(fx,c,kick,.35)
    for s in SC:
        for l in s['L']:
            for q in l:u,e=env(.05,.006,.0005);put(fx,q['t'],(rng.normal(size=len(u))*.4+np.sin(2*np.pi*(1500 if q['big'] else 2100)*u))*e,.2 if q['big'] else .07)
    u,e=env(1.4,.35);put(fx,CUT[-2]+.45*S[-1][1],(np.sin(2*np.pi*root*4*u)+.5*np.sin(2*np.pi*root*6*u))*e,.13)
    m=np.convolve(abs(vo),np.ones(4800)/4800,'same');mu*=1-.55*np.clip(m/.08,0,1);x=np.tanh((vo+mu+fx)*1.1);n=int(.5*SR);x[-n:]*=np.linspace(1,0,n);sf.write(path,x,SR)
big=[q['t'] for l in SC[0]['L'] for q in l];cover=int((max(big)+.35)*1000)
print(json.dumps(dict(length=round(END,2),cover_ms=cover,cuts=[round(c,2) for c in CUT])))
if sys.argv[2]=='--sheet':
    ts=[CUT[i+1]-.25 for i in range(len(CUT)-2)]+[END-.5];im=[cv2.resize(frame(x),(324,576),interpolation=cv2.INTER_AREA) for x in ts];Image.fromarray(np.hstack(im)).save(sys.argv[3]);sys.exit()
out=sys.argv[2];sound(out+'.wav')
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{Ht} -r {FPS} -i - -i {out}.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart -shortest'.split()+[out],stdin=subprocess.PIPE)
for n in range(int(END*FPS)):p.stdin.write(frame(n/FPS).tobytes())
p.stdin.close();assert p.wait()==0;os.remove(out+'.wav');Image.fromarray(frame(cover/1000)).save(os.path.splitext(out)[0]+'.jpg',quality=88);print('wrote',out)
