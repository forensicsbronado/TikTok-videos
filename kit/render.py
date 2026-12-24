import json,sys,subprocess,numpy as np,cv2,math,random,os
from PIL import Image,ImageDraw,ImageFont
from scipy.io import wavfile
J=json.load(open("caps.json"));T=J["T"];caps=J["caps"];FPS=30;N=int(T*FPS)
Q=json.load(open("scenes.json"));SC=Q["scenes"]
W,H=1080,1920;CX,CY=540,1090;SR=48000
random.seed(int(os.environ.get("CASE","4")))
COL=[(255,196,61),(255,111,97),(214,92,255),(92,140,255),(61,220,220),(96,230,130)]
R0,GAP=175,37;NR=9
rings=[dict(r=R0+i*GAP,a=random.random()*6.28,w=(1 if i%2 else -1)*(.9+.25*random.random()),c=i) for i in range(NR)]
x,y,vx,vy=0.,-40.,230.,0.;parts=[];nc=NR;last=0;fr=[];hits=[];brk=[];trail=[];HALF=.42;SUB=8;dt=1/FPS/SUB
for f in range(N):
    for s in range(SUB):
        tt=f/FPS+s*dt;vy+=900*dt;x+=vx*dt;y+=vy*dt
        for i,q in enumerate(rings):
            q["a"]+=q["w"]*dt;tr=R0+i*GAP;q["r"]+=(tr-q["r"])*min(1,7*dt)
        q=rings[0];d=math.hypot(x,y);L=q["r"]-7-22
        if d>L:
            an=math.atan2(y,x);df=(an-q["a"]+math.pi)%(2*math.pi)-math.pi
            h=HALF+max(0,tt-last-2.2)*.5
            if tt-last>.9 and abs(df)<h:
                for k in range(70):
                    b=q["a"]+HALF+random.random()*(6.28-2*HALF);sp=random.uniform(80,420)
                    parts.append([q["r"]*math.cos(b),q["r"]*math.sin(b),math.cos(b)*sp,math.sin(b)*sp-120,tt,random.uniform(3,8),q["c"]])
                rings.pop(0);rings.append(dict(r=R0+NR*GAP,a=random.random()*6.28,w=(1 if nc%2 else -1)*(.9+.25*random.random()),c=nc));nc+=1;last=tt;brk.append(tt)
            else:
                nx,ny=x/d,y/d;vn=vx*nx+vy*ny
                if vn>0:
                    vx-=2*vn*nx;vy-=2*vn*ny
                    sp=math.hypot(vx,vy);k=random.uniform(560,700)/sp;j=random.uniform(-.25,.25)
                    vx,vy=(vx*math.cos(j)-vy*math.sin(j))*k,(vx*math.sin(j)+vy*math.cos(j))*k;hits.append(tt)
                x,y=nx*L,ny*L
    t=f/FPS
    for p in parts:p[0]+=p[2]/FPS;p[1]+=p[3]/FPS;p[3]+=700/FPS
    parts=[p for p in parts if t-p[4]<.8]
    trail=(trail+[(x,y)])[-14:]
    fr.append((x,y,list(trail),[(q["r"],q["a"],q["c"]) for q in rings],[tuple(p) for p in parts]))
if sys.argv[1]=="audio":
    n=int(T*SR);v=np.load("voice.npy")[:n];m=np.zeros(n+SR);sc=[0,3,5,7,10,12,15]
    for k,h in enumerate(hits):
        z=np.arange(int(.22*SR))/SR;g=330*2**(sc[(k*3)%7]/12);i=int(h*SR);m[i:i+len(z)]+=.05*np.sin(2*np.pi*g*z)*np.exp(-z*22)
    for h in brk:
        z=np.arange(int(.5*SR))/SR;i=int(h*SR);m[i:i+len(z)]+=(.07*np.sin(2*np.pi*880*z)+.05*np.sin(2*np.pi*1320*z))*np.exp(-z*10)
    z=np.arange(n)/SR;pad=sum(np.sin(2*np.pi*f*z+f) for f in(55,82.5,110,130.8))*.018*(.7+.3*np.sin(2*np.pi*.1*z))
    rg=np.random.default_rng(1)
    for i,_ in SC[1:]:
        q=int(.35*SR);a=max(0,int((J["lines"][i]-.2)*SR));w=np.convolve(rg.normal(size=q),np.ones(24)/24,"same")*np.sin(np.linspace(0,np.pi,q))**2*.1;e=min(n,a+q);m[a:e]+=w[:e-a]
    o=.8*v+.75*m[:n]+pad;o[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR));wavfile.write("mix.wav",SR,(np.clip(o,-1,1)*32767).astype(np.int16));sys.exit()
yy=np.linspace(0,1,H)[:,None,None];bg=np.repeat((np.array([20,16,34])*(1-yy)+np.array([8,8,16])*yy),W,1).astype(np.uint8)
F="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
im=Image.fromarray(bg);d=ImageDraw.Draw(im);f=ImageFont.truetype(F,36);d.text((540,148),"REAL FORENSIC CASE",font=f,fill=(255,196,61),anchor="mm");bg=np.array(im)
IY,IH=190,820;GY,GS=1462,.66;CAPY=960
fade=np.ones((IH,W,3),np.float32);k=np.linspace(1,0,150)[:,None,None];fade[-150:]=k;fade[:24]=np.linspace(0,1,24)[:,None,None]
F8=(fade*255).astype(np.uint8);under=(bg[IY:IY+IH]*(1-fade)).astype(np.uint8)
art={}
def pic(n):
    if n not in art:
        if len(art)>2:art.clear()
        b=np.array(Image.open(f"art/{n}_b.png").convert("RGB"));a=np.array(Image.open(f"art/{n}_f.png").convert("RGBA"));al=a[...,3:];rgb=(a[...,:3].astype(np.uint16)*al//255).astype(np.uint8)
        art[n]=(b,rgb,255-np.repeat(al,3,2))
    return art[n]
starts=[max(0,J["lines"][i]-.08) if i else 0 for i,_ in SC]+[T]
def scene(t):
    i=max(k for k in range(len(SC)) if starts[k]<=t);n=SC[i][1];u=t-starts[i];D=starts[i+1]-starts[i];q=min(1,u/max(D,2.5))
    b,fg,ia=pic(n);pop=.10*max(0,1-u/.22)**2;dr=(1 if i%2 else -1)
    def warp(im,z,dx,dy,border):
        s=z/1.15;h,w=im.shape[:2];return cv2.warpAffine(im,np.float32([[s,0,W/2+dx-s*w/2],[0,s,IH/2+dy-s*h/2]]),(W,IH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if border is None else cv2.BORDER_CONSTANT,borderValue=border or 0)
    B=warp(b,1.03+.05*q+pop*.5,dr*14*(q-.5),0,None);zf=.93+.09*q+pop;dx=-dr*20*(q-.5);dy=5*math.sin(t*1.7)
    full=n in FULL
    if full:zf=1.03+.08*q+pop;dx=0;dy=0
    A=warp(fg,zf,dx,dy,None if full else None);M=warp(ia,zf,dx,dy,None)
    o=cv2.add(cv2.multiply(B,M,scale=1/255),A)
    if n in FLASH:
        p=int(t*5)%4;tint=np.array([[255,120,130],[255,255,255],[120,170,255],[255,255,255]][p],np.float32)/255;o=cv2.multiply(o,(*tint.tolist(),1))
    if i and u<.1:o=cv2.addWeighted(o,1,np.full_like(o,255),.35*(1-u/.1),0)
    return cv2.add(cv2.multiply(o,F8,scale=1/255),under)
FLASH=set(Q["flash"]);FULL=set(Q["full"])
cache={}
def cap(w,hl):
    if (w,hl) not in cache:
        s=140;f=ImageFont.truetype(F,s)
        while f.getlength(w)>900:s-=4;f=ImageFont.truetype(F,s)
        im=Image.new("RGBA",(W,200),(0,0,0,0));ImageDraw.Draw(im).text((540,100),w,font=f,fill=(255,214,51) if hl else (255,255,255),stroke_width=11,stroke_fill=(0,0,0),anchor="mm")
        a=np.array(im);cache[w,hl]=(a[...,:3].astype(np.float32),a[...,3:].astype(np.float32)/255)
    return cache[w,hl]
P=lambda a,b:(int((CX+a*GS)*16),int((GY+b*GS)*16))
def draw(i):
    x,y,tr,rs,ps=fr[i];t=i/FPS;g=bg.copy()
    for r,a,c in rs:
        col=COL[c%6];fd=min(1,max(0,(R0+NR*GAP-r)/GAP));col=tuple(int(k*fd+14*(1-fd)) for k in col)
        th=np.linspace(a+HALF,a+2*math.pi-HALF,140);pt=np.stack([(CX+GS*r*np.cos(th))*16,(GY+GS*r*np.sin(th))*16],1).astype(np.int32)
        cv2.polylines(g,[pt],False,col,10,cv2.LINE_AA,4)
    for p in ps:
        k=1-(t-p[4])/.8;cv2.circle(g,P(p[0],p[1]),int(p[5]*GS*max(k,0)*16),COL[p[6]%6],-1,cv2.LINE_AA,4)
    for k,(a,b) in enumerate(tr):
        u=(k+1)/len(tr);cv2.circle(g,P(a,b),int(20*GS*u*16),tuple(int(v*u*.5+16) for v in(255,255,255)),-1,cv2.LINE_AA,4)
    cv2.circle(g,P(x,y),int(22*GS*16),(255,255,255),-1,cv2.LINE_AA,4)
    g[IY:IY+IH]=scene(t)
    cur=[c for c in caps if c[0]<=t+.02]
    if cur and t<cur[-1][1]+.3:
        rgb,al=cap(cur[-1][2],cur[-1][3]);o=g[CAPY:CAPY+200];g[CAPY:CAPY+200]=(o*(1-al)+rgb*al).astype(np.uint8)
    return g
if sys.argv[1]=="still":
    Image.fromarray(np.hstack([cv2.resize(draw(int(float(s)*FPS)),(540,960),interpolation=cv2.INTER_AREA) for s in sys.argv[2:]])).save("still.png");sys.exit()
k=int(sys.argv[1]);cv2.setNumThreads(1);a,b=(0,N//2) if k==0 else (N//2,N)
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p tmp{k}.mp4",shell=True,stdin=subprocess.PIPE)
for i in range(a,b):p.stdin.write(draw(i).tobytes())
p.stdin.close();assert p.wait()==0;os.rename(f"tmp{k}.mp4",f"p{k}.mp4")
