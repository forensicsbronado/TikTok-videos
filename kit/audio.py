# usage: python audio.py 3|4   reads script.txt (one spoken line per line, * before yellow words) and optional say.json
import sys,os,json,subprocess,difflib,numpy as np,onnxruntime as rt
from kokoro_onnx import Kokoro
KD=os.path.expanduser(os.environ.get("KOKORO_DIR","~/kokoro"))
VOICES={"3":({"am_michael":.6,"am_onyx":.4},.95),"4":({"af_heart":.65,"af_nicole":.35},1.0)}
S=[l.strip() for l in open("script.txt",encoding="utf-8") if l.strip()]
say=json.load(open("say.json")) if os.path.exists("say.json") else {}
GAP=.24;SR=48000
mix,speed=VOICES[sys.argv[1]]
# expose the model's own per-sound durations so captions follow the real speech
D="/encoder/Clip_output_0";n=D.encode();vi=b"\x0a"+bytes([len(n)])+n;g=b"\x62"+bytes([len(vi)])+vi
m=open(KD+"/kokoro-v1.0.onnx","rb").read()+b"\x3a"+bytes([len(g)])+g
k=Kokoro(KD+"/kokoro-v1.0.onnx",KD+"/voices-v1.0.bin");k.sess=rt.InferenceSession(m,providers=["CPUExecutionProvider"]);k.has_timings=True;del m
st=sum(w*k.get_voice_style(v) for v,w in mix.items()).astype(np.float32)
ph=lambda s:k.tokenizer.phonemize(s,"en-us")
SKIP=set("ˈˌː ,.?!;:")
t=.15;out=[];caps=[]
for l in S:
    ws=l.split();sp=[]
    for x in ws:
        x=x.replace("*","")
        for a,b in say.items():x=x.replace(a,b)
        sp.append(x)
    a,r,tm=k.create_timed(ph(" ".join(sp)),voice=st,speed=speed,is_phonemes=True);a=np.squeeze(a)
    line=[(q.phoneme,q.start,q.end) for q in tm if q.phoneme not in SKIP]
    ref=[(c,j) for j,x in enumerate(sp) for c in ph(x) if c not in SKIP]
    M=difflib.SequenceMatcher(None,[c for c,_ in ref],[c for c,_,_ in line],autojunk=False)
    mp={}
    for op,i1,i2,j1,j2 in M.get_opcodes():
        for i in range(i1,i2):
            if j2>j1:mp[i]=min(j1+(i-i1),j2-1)
            else:mp[i]=min(j1,len(line)-1)
    first={}
    for i,(c,j) in enumerate(ref):first.setdefault(j,mp[i])
    if M.ratio()<.75:print("CHECK",round(M.ratio(),2),l)
    on=np.where(abs(a)>.01)[0];s0=max(0,on[0]-240);s1=min(len(a),on[-1]+1200);a=a[s0:s1]
    fd=np.minimum(1,np.arange(len(a))/60)*np.minimum(1,np.arange(len(a))[::-1]/600);a=a*fd
    st_=[max(0,line[first[j]][1]-s0/r) for j in range(len(ws))];st_[0]=0;d=len(a)/r
    for j,x in enumerate(ws):
        e=st_[j+1] if j+1<len(ws) else d
        caps.append([t+st_[j],t+e,x.replace("*","").strip(".,").upper(),x[0]=="*"])
        if e-st_[j]<.05:print("SHORT",x,round(e-st_[j],3))
    out.append((t,a));t+=d+GAP
T=t+.5;v=np.zeros(int(T*r)+r)
for s,a in out:i=int(s*r);v[i:i+len(a)]+=a
v[:int(T*r)].astype("<f4").tofile("v.raw")
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(r),"-ac","1","-i","v.raw","-ar",str(SR),"-f","f32le","v48.raw"],check=True)
v=np.fromfile("v48.raw","<f4").astype(float);v=np.pad(v,(0,SR));v/=abs(v).max();np.save("voice.npy",v[:int(T*SR)])
json.dump({"T":T,"caps":caps,"lines":[s for s,_ in out]},open("caps.json","w"));print(round(T,2),len(caps))
