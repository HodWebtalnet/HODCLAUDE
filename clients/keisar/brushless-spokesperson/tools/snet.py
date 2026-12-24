# snet.py video [audio] [start] [dur] : SyncNet offset(frames @25fps)/confidence + mismatched-audio control
import sys, subprocess, numpy as np, cv2, torch, mediapipe as mp, python_speech_features as psf
from scipy.signal import medfilt
R='/tmp/claude-0/s/864491050138/scratchpad/'; sys.path.insert(0,R+'sn/syncnet_python')
from SyncNetModel import S as Net
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
torch.set_grad_enabled(False); torch.set_num_threads(2)
v=sys.argv[1]; a=sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else v; ss=sys.argv[3] if len(sys.argv)>3 else '0'; du=sys.argv[4] if len(sys.argv)>4 else '8'
w,h=[int(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',v],capture_output=True,text=True).stdout.strip().strip(',').split(',')[:2]]
F=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',ss,'-t',du,'-i',v,'-vf','fps=25','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w,3)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',ss,'-t',du,'-i',a,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)
det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=R+'mp/fl.task'),running_mode=vision.RunningMode.IMAGE,num_faces=1))
P=[]; z=2 if w<600 else 1; ch=int(h*.6)
for f in F:
    g=cv2.resize(f[:ch],None,fx=z,fy=z); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(g[...,::-1])))
    if r.face_landmarks: q=np.array([(p.x*w,p.y*ch) for p in r.face_landmarks[0]]); mn,mx=q.min(0),q.max(0); mn=mn+[0,.12*(mx-mn)[1]]; P.append([(mn+mx)[0]/2,(mn+mx)[1]/2,max(mx-mn)/2])
    else: P.append([np.nan]*3)
P=np.array(P); ok=~np.isnan(P[:,0]); P=np.stack([medfilt(np.interp(np.arange(len(P)),np.flatnonzero(ok),P[ok,k]),13) for k in range(3)],1)
C=[]
for f,(cx,cy,b) in zip(F,P):
    pd=int(b*1.8); g=np.pad(f,((pd,pd),(pd,pd),(0,0)),constant_values=110); mx,my=cx+pd,cy+pd
    C.append(cv2.resize(g[int(my-b):int(my+b*1.8),int(mx-b*1.4):int(mx+b*1.4)],(224,224)))
C=torch.from_numpy(np.stack(C)).permute(3,0,1,2).float()
net=Net(num_layers_in_fc_layers=1024); net.load_state_dict(__import__('safeload').load(R+'sn/sn.model')); net.eval()
def af(x): m=torch.from_numpy(psf.mfcc(x,16000).T.copy()).float()[None,None]; n=(m.shape[-1]-20)//4; return torch.cat([net.forward_aud(torch.cat([m[...,i*4:i*4+20] for i in range(s,min(n,s+20))])) for s in range(0,n,20)])
n=len(C[0])-5; V=torch.cat([net.forward_lip(torch.stack([C[:,i:i+5] for i in range(s,min(n,s+20))])) for s in range(0,n,20)])
def score(A,vs=15):
    k=min(len(V),len(A)); Ap=torch.nn.functional.pad(A[:k],(0,0,vs,vs)); D=torch.stack([(V[i]-Ap[i:i+2*vs+1]+1e-6).norm(dim=1) for i in range(k)]).mean(0); j=int(D.argmin()); return vs-j,float(D.median()-D.min()),float(D.min())
A=af(x); print('%s face %.0f%% | match: offset %+d conf %.2f dist %.2f'%(v,100*ok.mean(),*score(A)),'| wrong audio: offset %+d conf %.2f dist %.2f'%score(torch.roll(A,len(A)//2,0)))
