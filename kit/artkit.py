# Each scene = (background svg, foreground svg), 1080x900. Foreground moves more than background.
import math,random,subprocess,os,json
W,H=1080,900
DEF='''<defs>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1030"/><stop offset=".6" stop-color="#1d2a5e"/><stop offset="1" stop-color="#3a3f7a"/></linearGradient>
<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14060f"/><stop offset=".6" stop-color="#5a1026"/><stop offset="1" stop-color="#b3263a"/></linearGradient>
<linearGradient id="teal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#041a24"/><stop offset="1" stop-color="#0f5d66"/></linearGradient>
<linearGradient id="amber" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1009"/><stop offset="1" stop-color="#8a4b16"/></linearGradient>
<linearGradient id="board" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a5a34"/><stop offset="1" stop-color="#4d2d18"/></linearGradient>
<linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5d7088"/><stop offset=".45" stop-color="#d8e4f0"/><stop offset="1" stop-color="#4a5a70"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c4" stop-opacity=".75"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></linearGradient>
<radialGradient id="gw"><stop offset="0" stop-color="#fff6d8" stop-opacity=".95"/><stop offset="1" stop-color="#ffd977" stop-opacity="0"/></radialGradient>
<radialGradient id="gr"><stop offset="0" stop-color="#ff3b4e" stop-opacity=".9"/><stop offset="1" stop-color="#ff3b4e" stop-opacity="0"/></radialGradient>
<radialGradient id="gb"><stop offset="0" stop-color="#4aa3ff" stop-opacity=".9"/><stop offset="1" stop-color="#4aa3ff" stop-opacity="0"/></radialGradient>
<radialGradient id="gt"><stop offset="0" stop-color="#3dffe0" stop-opacity=".7"/><stop offset="1" stop-color="#3dffe0" stop-opacity="0"/></radialGradient>
<radialGradient id="cot" cx=".38" cy=".32"><stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#e6ecf5"/><stop offset="1" stop-color="#a9b6cc"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
<filter id="b8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="b20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter></defs>'''
K="#070a18"
def R(x,y,w,h,f,r=0,e=""):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {e}/>'
def C(x,y,r,f,e=""):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
def P(d,f="none",s="none",w=0,e=""):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {e}/>'
def T(x,y,s,t,f="#fff",e=""):return f'<text x="{x}" y="{y}" font-family="Poppins" font-weight="700" font-size="{s}" fill="{f}" text-anchor="middle" {e}>{t}</text>'
def G(s,t):return f'<g transform="{t}">{s}</g>'
def sky(g="night"):return R(0,0,W,H,f"url(#{g})")
def glow(x,y,r,k="gw"):return C(x,y,r,f"url(#{k})")
def city(seed,base,c,lit="#ffcf6b",hmin=140,hmax=420):
    r=random.Random(seed);x=-20;o=""
    while x<W:
        w=r.randint(70,150);h=r.randint(hmin,hmax);y=base-h
        o+=P(f"M{x} {H}V{y}l{w/2} {-r.choice([0,0,50,70])}l{w/2} {0}V{H}z" if 0 else f"M{x} {H}V{y}L{x+w/2} {y-r.choice([0,45,65])}L{x+w} {y}V{H}z",c)
        if lit:
            for a in range(int(x)+16,int(x+w)-24,30):
                for b in range(y+24,base-20,44):
                    if r.random()<.3:o+=R(a,b,13,19,lit,2,'opacity=".85"')
        x+=w+r.randint(0,10)
    return o
def stars(seed,n=60):
    r=random.Random(seed);return "".join(C(r.randint(0,W),r.randint(0,420),r.choice([1.5,2,3]),"#fff",f'opacity="{r.uniform(.3,.9):.2f}"') for _ in range(n))
def moon(x,y,r=60):return glow(x,y,r*3.2)+C(x,y,r,"#fff3cf")+C(x-r*.3,y-r*.2,r*.18,"#e8d5a0")+C(x+r*.3,y+r*.3,r*.13,"#e8d5a0")
def woman(x,y,s,c=K,face=None,rim=None):  # noir figure: fedora, wavy hair, trench coat
    r=rim or "none";w=5 if rim else 0
    b=P("M-46 210V262C-130 280-186 306-206 380L-250 760H250L206 380C186 306 130 280 46 262V210z",c,r,w)
    b+=P("M-84 70C-104 120-98 170-122 206C-136 230-120 252-96 246C-70 262-44 250-34 230H34C44 250 70 262 96 246C120 252 136 230 122 206C98 170 104 120 84 70z",c,r,w)
    b+=P("M-56 70C-60 130-40 204 0 206C40 204 60 130 56 70z",face or "#3a3348")
    b+=P("M-58 76C-62 130-66 170-52 200C-84 170-90 110-80 70zM58 76C62 130 66 170 52 200C84 170 90 110 80 70z",c)
    b+=P("M-96 330L-44 256L0 330L44 256L96 330L30 420L0 350L-30 420z",c,rim or "#3a3f5e",4)+P("M0 420V760","none",rim or "#3a3f5e",3)
    b+=P("M-150 74C-120 40-96 50-84 44C-84-30-60-52-26-46C-10-40 10-40 26-46C60-52 84-30 84 44C96 50 120 40 150 74C90 100-90 100-150 74z",c,r,w)+P("M-84 40C-40 58 40 58 84 40V22C40 40-40 40-84 22z",rim or "#ff3b4e")
    return G(b,f"translate({x} {y}) scale({s})")
def cop(x,y,s,c=K,rim="#5fa8ff"):
    b=P("M-92 38C-60 4 60 4 92 38L84 66H-84z",c,rim,4)+P("M-96 66H96L78 86H-78z",c,rim,3)+P("M-58 80C-60 150-34 180 0 180C34 180 60 150 58 80z",c)
    b+=P("M-34 170V206C-130 222-168 262-176 340L-190 620H190L176 340C168 262 130 222 34 206V170z",c,rim,4)+P("M0 24l7 13 15 2-11 10 3 15-14-7-14 7 3-15-11-10 15-2z","#ffc43d")
    return G(b,f"translate({x} {y}) scale({s})")
def helix(cx,cy,L,A,ang=0,c1="#3dffe0",c2="#ff4fa3",turns=2.4,w=15):
    n=90;a=[];b=[];o=""
    for i in range(n+1):
        u=i/n;y=(u-.5)*L;p=u*turns*2*math.pi;a.append((A*math.sin(p),y));b.append((-A*math.sin(p),y))
    for i in range(3,n,5):
        (x1,y1),(x2,y2)=a[i],b[i];m=(x1+x2)/2
        if abs(x1-x2)>16:o+=P(f"M{x1:.0f} {y1:.0f}H{m:.0f}","none","#ffd166",w*.55)+P(f"M{m:.0f} {y1:.0f}H{x2:.0f}","none","#7cc4ff",w*.55)
    q=lambda z:"M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in z)
    g=P(q(a),"none",c1,w)+P(q(b),"none",c2,w)
    return G(G(g,"")+o+g,f"translate({cx} {cy}) rotate({ang})")
def swab(cx,cy,L,s=1,ang=0):
    g=R(-9,-L/2,18,L,"#f3dfb8",9)+R(-9,-L/2,6,L,"#fff5dd",3)
    for k in(-1,1):g+=G(f'<ellipse cx="0" cy="0" rx="36" ry="66" fill="url(#cot)"/>'+P("M-20 -20C-5 -32 8 -28 20 -16M-24 10C-6 -4 10 2 24 12","none","#c3cee0",3),f"translate(0 {k*L/2})")
    return G(g,f"translate({cx} {cy}) rotate({ang}) scale({s})")
def lens(cx,cy,r,inner=""):
    return P(f"M{cx+r*.72} {cy+r*.72}L{cx+r*1.5} {cy+r*1.5}","none","#2a1a12",r*.26)+P(f"M{cx+r*.95} {cy+r*.95}L{cx+r*1.5} {cy+r*1.5}","none","#a9632c",r*.17)+C(cx,cy,r,"#bfe9ff",'opacity=".16"')+inner+f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#steel)" stroke-width="{r*.12}"/>'+P(f"M{cx-r*.7} {cy-r*.2}A{r*.74} {r*.74} 0 0 1 {cx-r*.1} {cy-r*.73}","none","#fff",r*.05,'opacity=".7"')
def finger(cx,cy,s,c):
    o=""
    for i in range(1,9):
        r=i*17;o+=P(f"M{-r} {40+i*7}V0A{r} {r*1.15} 0 0 1 {r} 0V{40+i*5}","none",c,8,f'stroke-dasharray="{60+i*23} {9+i%3*6}"')
    return G(o+P("M0 0V46","none",c,8),f"translate({cx} {cy}) scale({s})")
def card(x,y,w,h,rot,body,c="#f4ecd8"):
    return G(R(7,10,w,h,"#000",6,'opacity=".35"')+R(0,0,w,h,c,6)+body+C(w/2,10,13,"#ff3b4e")+C(w/2-4,6,4,"#ffb3ba"),f"translate({x} {y}) rotate({rot})")
def string(p):return P("M"+"L".join(f"{a} {b}" for a,b in p),"none","#000",7,'opacity=".3" transform="translate(4 7)"')+P("M"+"L".join(f"{a} {b}" for a,b in p),"none","#ff3b4e",6)
def germ(x,y,r,c,dead=0):
    o="".join(P(f"M{x} {y}L{x+math.cos(a)*r*1.4:.0f} {y+math.sin(a)*r*1.4:.0f}","none",c,r*.17) for a in [i*math.pi/5 for i in range(10)])+C(x,y,r,c)
    q=r*.13
    for e in(-1,1):
        ex=x+e*r*.36;ey=y-r*.12
        o+=P(f"M{ex-q} {ey-q}L{ex+q} {ey+q}M{ex+q} {ey-q}L{ex-q} {ey+q}","none",K,r*.1) if dead else C(ex,ey,r*.17,"#fff")+C(ex,ey+2,r*.09,K)
    return G(o+P(f"M{x-r*.3} {y+r*.45}Q{x} {y+(r*.2 if dead else r*.7)} {x+r*.3} {y+r*.45}","none",K,r*.1),"")
def tape(y,rot,t="POLIZEI"):
    return G(R(-100,y,1300,74,"#ffc43d")+"".join(T(60+i*330,y+54,46,t,"#14100a") for i in range(4))+"".join(P(f"M{205+i*330} {y}l30 0l-30 74l-30 0z","#14100a") for i in range(4)),f"rotate({rot} 540 {y})")
def cork():
    r=random.Random(5);return sky("board")+"".join(C(r.randint(0,W),r.randint(0,H),r.randint(2,5),r.choice(["#3a2110","#a9744a"]),'opacity=".5"') for _ in range(260))+R(0,0,W,H,"url(#vig)")
def pins(n):
    nm=["GERMANY","AUSTRIA","FRANCE"];pos=[(395,150,-4),(655,440,6),(90,430,-7)];o=""
    pts=[(540,170),(810,462),(235,440)]
    for i in range(n):
        x,y,a=pos[i];hot=i==n-1
        o+=card(x,y,300,250,a,R(20,28,260,140,"#1d2a5e",4)+city(20+i,0,K) .replace("V900","V0") *0+G(P("M0 140V90l30-26 30 26v-40l26-30 26 30v50h40V70l34-30 34 30v70z",K)+C(215,34,16,"#fff3cf"),"translate(24 28)")+T(150,220,46,nm[i],"#c8102e" if hot else "#1b1b1b"))
    if n>1:o+=string(pts[:n]+([pts[0]] if n==3 else []))
    return o
def bav(q):
    r=random.Random(8);sh="M430 250L560 215L650 270L735 330L815 420L770 520L690 560L700 640L600 625L520 660L430 610L340 600L365 500L330 420L395 360z"
    g="".join(P(f"M{x} 0V{H}","none","#2d8f93",2,'opacity=".3"') for x in range(0,W,90))+"".join(P(f"M0 {y}H{W}","none","#2d8f93",2,'opacity=".3"') for y in range(0,H,90))
    d=""
    for _ in range(400):
        a=r.uniform(0,6.28);k=r.uniform(1.0,1.5);x=570+math.cos(a)*330*k;y=430+math.sin(a)*285*k
        if 30<x<1050 and 40<y<800 and d.count("url(#gr)")<34:d+=glow(x,y,38,"gr")+C(x,y,10,"#ff5a68")
    return sky("teal")+g+R(0,0,W,H,"url(#vig)"),d+P(sh,"#3dffe0","none",0,'opacity=".35" filter="url(#b20)"')+P(sh,"#0c3d47","#3dffe0",7)+T(570,440,74,"BAVARIA")+T(570,520,48,q,"#3dffe0")
def conveyor(y):
    return R(0,y,W,44,"#26344f")+R(0,y,W,8,"#6f86ab")+"".join(C(60+i*120,y+66,28,"#3b4c6e")+C(60+i*120,y+66,10,"#8fa3c4") for i in range(9))
def sketch(x,y,a,hair,extra):
    return card(x,y,290,390,a,R(20,30,250,280,"#fffaf0",3)+hair+P("M145 100C98 100 90 140 92 185C95 240 122 268 145 268C168 268 195 240 198 185C200 140 192 100 145 100z","#fff","#333",5)+extra+T(145,362,40,"SUSPECT?","#c8102e"))
eyes=C(122,180,6,"#333")+C(168,180,6,"#333")+P("M145 188l-7 28h12M122 240q23 10 46 0","none","#333",4)
def build(S):
    os.makedirs("art",exist_ok=True);
    for n,(b,f) in S.items():
        for k,v in(("b",b),("f",f)):
            open(f"art/{n}_{k}.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 900">{DEF}{v}</svg>')
            subprocess.run(["rsvg-convert","-w","1242","-h","1035",f"art/{n}_{k}.svg","-o",f"art/{n}_{k}.png"],check=True)
    from PIL import Image
    ims=[]
    for n in S:
        a=Image.open(f"art/{n}_b.png").convert("RGBA");a.alpha_composite(Image.open(f"art/{n}_f.png").convert("RGBA"));ims.append(a.convert("RGB").resize((360,300)))
    c=6;sh=Image.new("RGB",(360*c,300*-(-len(ims)//c)))
    for i,m in enumerate(ims):sh.paste(m,(i%c*360,i//c*300))
    sh.save("artsheet.png");print(list(S))
