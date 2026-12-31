"""Trim VO, transcribe it back as a check, and fit the scripted words onto the recognised word times."""
import sys,os,json,re,difflib,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from script import LINES
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
vo,mdl=sys.argv[1:3];m=WhisperModel(mdl,device='cpu',compute_type='int8',cpu_threads=4);out={}
norm=lambda w:re.sub(r'[^a-zñ]','',w.lower())
for i,s,t,_ in LINES:
    x,sr=sf.read(f'{vo}/{i}.wav');x=x if x.ndim==1 else x.mean(1);e=np.convolve(np.abs(x),np.ones(960)/960,'same');on=np.where(e>.0042)[0];a,b=max(0,on[0]-1400),min(len(x),on[-1]+3600);x=x[a:b];e=np.convolve(np.abs(x),np.ones(3600)/3600,'same');x=x*np.minimum(4,(.05/(e+.006))**.45);x=x/np.sqrt(np.mean(x[np.abs(x)>.01]**2))*.13;x=np.tanh(x*1.05);f=np.linspace(0,1,600);x[:600]*=f;x[-2400:]*=np.linspace(1,0,2400);sf.write(f'{vo}/t_{i}.wav',x,sr)
    seg,_i=m.transcribe(resample_poly(x,1,sr//16000).astype('f4'),language='tl',word_timestamps=True,initial_prompt='Si Maya at si Kuya Berto. Resibo, kandado, upa.');W=[w for q in seg for w in q.words];R=t.split();A=[norm(w.word) for w in W];B=[norm(w) for w in R];T=[None]*len(R)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): T[j1+k]=(W[i1+k].start,W[i1+k].end)
        elif tag=='replace':
            u,v=W[i1].start,W[i2-1].end;L=[len(B[k])+1 for k in range(j1,j2)];c=np.cumsum([0]+L)/sum(L)
            for k in range(j2-j1): T[j1+k]=(u+(v-u)*c[k],u+(v-u)*c[k+1])
    for k in range(len(T)):
        if T[k] is None: p=T[k-1][1] if k else 0;n=next((q[0] for q in T[k+1:] if q),len(x)/sr);T[k]=(p,max(p+.05,n))
    out[i]=dict(dur=len(x)/sr,words=[(R[k],round(float(T[k][0]),3),round(float(T[k][1]),3)) for k in range(len(R))]);print(i,round(len(x)/sr,2),'|',''.join(w.word for w in W),'| match %.2f'%difflib.SequenceMatcher(None,' '.join(A),' '.join(B)).ratio(),flush=True)
json.dump(out,open(f'{vo}/align.json','w'))
