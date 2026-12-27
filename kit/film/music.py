import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=28.5;N=int(D*SR);r=np.random.default_rng(5);B=.5
bus={k:np.zeros((N,2)) for k in('dry','wet','pump')}
def put(b,t,x,g=1,pan=0):
  i=int(t*SR);x=np.asarray(x);
  if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
  if i<0:x=x[-i:];i=0
  m=min(len(x),N-i)
  if m>0:bus[b][i:i+m]+=x[:m]*g
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
lp=lambda x,c:sosfilt(butter(2,c,'low',fs=SR,output='sos'),x,axis=0);hp=lambda x,c:sosfilt(butter(2,c,'high',fs=SR,output='sos'),x,axis=0)
def pluck(m,d=.7,br=1.):
  t=T(d);o=np.zeros_like(t)
  for det in(-.04,.05):
    F=f(m+det)
    for k in range(1,14):
      if F*k<15000:o+=np.sin(2*np.pi*F*k*t+k*.7)*np.exp(-t*(3.5+k*2.6/br))/k
  return o*np.minimum(1,t/.002)*.35
def pad(ms,d,c=1800):
  t=T(d);o=np.zeros((len(t),2))
  for m in ms:
    for j,det in enumerate((-.09,-.03,.04,.1)):
      F=f(m+det);ph=r.random();s=2*((F*t+ph)%1)-1;o[:,j%2]+=s
  o=lp(lp(o,c),c);e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5);return o*e[:,None]*.05
def bass(m,d):
  t=T(d);F=f(m);x=np.sin(2*np.pi*F*t)+.45*np.sin(4*np.pi*F*t)+.2*np.sin(6*np.pi*F*t);return np.tanh(x*1.4)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)*.5
def kick():t=T(.42);return np.tanh(2.2*np.sin(2*np.pi*(46*t+11*(1-np.exp(-t*32))))*np.exp(-t*8.5))+hp(r.normal(size=len(t)),3000)*np.exp(-t*420)*.25
def clap():
  t=T(.32);x=sosfilt(butter(2,[900,6500],'band',fs=SR,output='sos'),r.normal(size=len(t)));return x*(np.exp(-t*17)+sum(np.exp(-np.maximum(t-a,0)*280)*(t>=a) for a in(0,.011,.022)))*.55
def hat(o=0):t=T(.3 if o else .07);return hp(r.normal(size=len(t)),7500)*np.exp(-t*(14 if o else 75))
def whoosh(d,up=.7):
  n=int(d*SR);u=np.linspace(0,1,n);x=r.normal(size=(n,2));o=np.zeros((n,2))
  for lo,hi,c in((200,700,.25),(700,2200,.5),(2200,6000,.72),(6000,14000,.85)):o+=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)*np.exp(-((u-c)/.17)**2)[:,None]
  return o*np.where(u<up,(u/up)**2,((1-u)/(1-up))**1.5)[:,None]
def boom():t=T(2.6);return np.tanh(1.8*np.sin(2*np.pi*(36*t+16*(1-np.exp(-t*14))))*np.exp(-t*1.9))+lp(r.normal(size=len(t)),900)*np.exp(-t*9)*.5
# Fm9, Dbmaj7, Ab, Eb, two bars of 2 s each pair
CH=[(41,[60,63,65,68,72]),(37,[60,61,65,68,72]),(44,[60,63,68,70,75]),(39,[58,63,65,67,70])]
def ch(t):return CH[int(t//2)%4]
for k in range(int(D/2)+1):
  t=k*2.
  if t<24:c=ch(t);put('pump',t,pad([m-12 for m in c[1]]+c[1][:3],2.5,700 if t<5 else 1300 if t<11.5 else 2600),.55 if t<5 else .7 if t<11.5 else 1)
put('pump',23.5,pad([41,48,56,60,63,68,72],5,1500),1.1)
AR=[0,2,4,1,3,2,4,3]
t=0;i=0
while t<23.4:
  c=ch(t)[1];n=c[AR[i%8]]+(12 if i%16 in(5,13) else 0)
  if t<5:
    if i%2==0:put('wet',t,pluck(n,.9,.5),.3,.5*np.sin(i))
  elif t<11.25:put('dry',t,pluck(n,.6,.8),.24,.5*np.sin(i*1.7));put('wet',t,pluck(n,.6,.8),.14)
  elif t>=11.5:put('dry',t,pluck(n+12*(i%4==2),.6,1.4),.26,.6*np.sin(i*1.7));put('wet',t,pluck(n,.6,1.2),.15)
  t+=.25;i+=1
K=[]
for b in range(int(D/B)):
  t=b*B
  if 5<=t<11 and b%4==(10%4):K.append(t);put('dry',t,kick(),.62)
  if 5<=t<11 and b%4==(12%4):put('dry',t,clap(),.2);put('wet',t,clap(),.12)
  if 5<=t<11:put('dry',t+.25,hat(),.06,.3)
  if 11.5<=t<23.5:
    K.append(t);put('dry',t,kick(),.8);put('dry',t+.25,hat(1),.075,-.2);[put('dry',t+q*.125,hat(),.045*(1+.5*(q%2)),.3) for q in range(4)]
    if b%2==0:put('dry',t,clap(),.34);put('wet',t,clap(),.16)
for k in range(int(D/B)):
  t=k*B
  if 5<=t<11 and k%2==0:put('dry',t,bass(ch(t)[0]-0,.85),.34)
  if 11.5<=t<23.5:put('pump',t+.25,bass(ch(t+.25)[0],.22),.62);put('pump',t,bass(ch(t)[0],.2),.4)
# hits on the picture
put('dry',0,boom(),.5);put('wet',0,boom(),.2)
for t,g in((2.5,.45),(5,.4),(23.5,.8)):put('dry',t,boom(),g);put('wet',t,boom(),g*.4)
put('dry',2.5-.55,whoosh(.75),.35);put('dry',5-.7,whoosh(1.),.4);put('dry',8.0,whoosh(1.1,.6),.16);put('dry',9.5,whoosh(2.05,.97),.5);put('wet',9.5,whoosh(2.05,.97),.25);put('dry',23.5-.7,whoosh(.95),.45);put('dry',11.5,boom(),.75)
def ui(F,d=.07,k=60):t=T(d);return np.sin(2*np.pi*F*t)*np.exp(-t*k)
for j in range(11):put('dry',5.95+j*.07,hp(r.normal(size=int(.018*SR)),2500)*np.exp(-T(.018)*260),.13,.2)
for j in range(3):put('dry',6.95+j*.13,ui(520+110*j,.12,34),.16);put('wet',6.95+j*.13,ui(520+110*j,.12,34),.1)
put('dry',8.4,ui(150,.35,11)+.5*ui(158,.35,11),.4)
for j in range(5):put('dry',12.5+j*.1,ui(900+140*j,.06,70),.11,.4*(-1)**j);put('dry',13.2+j*.11,ui(330+60*j,.1,40),.12)
put('dry',19.5,ui(1300,.05,110)+hp(r.normal(size=int(.05*SR)),3000)*np.exp(-T(.05)*300)*.5,.3)
for j,F in enumerate((784,1174.7)):x=ui(F,.9,6)+.3*ui(F*2,.9,9);put('dry',20.15+j*.1,x,.1);put('wet',20.15+j*.1,x,.1)
for j,F in enumerate((1046.5,1396.9)):x=ui(F,1,6)+.35*ui(F*2.01,1,9);put('dry',21+j*.13,x,.17);put('wet',21+j*.13,x,.14)
# sidechain, reverb, glue
g=np.ones(N)
for k in K:
  i=int(k*SR);n=int(.34*SR);g[i:i+n]=np.minimum(g[i:i+n],.28+.72*np.linspace(0,1,n)[:len(g[i:i+n])]**.8)
bus['pump']*=g[:,None]
t=T(2.4);ir=r.normal(size=(len(t),2))*np.exp(-t*2.7)[:,None];ir=lp(hp(ir,250),6500);ir/=np.sqrt((ir**2).sum(0))
w=np.stack([fftconvolve(bus['wet'][:,c]+.25*bus['pump'][:,c],ir[:,c])[:N] for c in(0,1)],1)
m=bus['dry']+bus['pump']+w*.9;m=hp(m,28);n=int(1.1*SR);m[-n:]*=np.linspace(1,0,n)[:,None]**1.5;m=np.tanh(m*.95/np.percentile(abs(m),99.7));sf.write('m.wav',m*.9,SR);print(abs(m).max(),[round(float(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())),3) for a,b in((0,5),(5,11),(11.5,23),(24,28))])
