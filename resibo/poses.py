"""film -> poses.json. usage: poses.py align.json out.json [shot[:step]] ..."""
import sys,json;from shots import *
F=Film(sys.argv[1]);J=[];RES=dict(s1b=1.0,s5=1.0,s8=1.0,s4=.85,s6=1.0,s7b=.9,s9=.9,s11=.85,s3=.8,s2b=.6,s2a=.7,s7a=.4)
want=dict((a.split(':')+['1'])[:2] for a in sys.argv[3:]) or {k:'1' for k in F.shots}
for sh,st in want.items():
    a,b=F.shots[sh]
    fr=range(a,b) if st=='1' else [a+int((b-a-1)*q/ (int(st)-1 or 1)) for q in range(int(st))] if int(st)>1 else range(a,b)
    for f in fr:
        for k,x in enumerate(F.acts(sh,(f-a)/FPS,f/FPS)):
            p={('raise' if u=='raise_' else u):v for u,v in x[1].items()};J.append(dict(file=f'{sh}/{k}_{f:04d}.png',name=x[0],pose=p,light=x[2],s=RES[sh]))
json.dump(J,open(sys.argv[2],'w'));print(len(J),'sprites',{k:(v[1]-v[0])/FPS for k,v in F.shots.items()},'frames',F.nframes)
