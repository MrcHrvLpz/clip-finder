import sys,os,time,torch,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f   # removed in recent torch
from script import LINES,VOICES
from voxcpm import VoxCPM
out,mdl=sys.argv[1:3];only=sys.argv[3:];os.makedirs(out,exist_ok=True)
torch.set_num_threads(4);m=VoxCPM.from_pretrained(mdl,load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate
for k,(d,t) in VOICES.items():
    p=f'{out}/ref_{k}.wav'
    if not os.path.exists(p):
        torch.manual_seed(7);a=time.time();w=m.generate(text=d+t,cfg_value=2.0,inference_timesteps=10);sf.write(p,w,sr);print(k,len(w)/sr,time.time()-a,flush=True)
for i,s,t,_ in LINES:
    if only and i not in only: continue
    p=f'{out}/{i}.wav'
    if os.path.exists(p) and not only: continue
    torch.manual_seed(11);a=time.time();w=m.generate(text=t,prompt_wav_path=f'{out}/ref_{s}.wav',prompt_text=VOICES[s][1],reference_wav_path=f'{out}/ref_{s}.wav',cfg_value=2.0,inference_timesteps=10);sf.write(p,w,sr);print(i,round(len(w)/sr,2),round(time.time()-a,1),flush=True)
