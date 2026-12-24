# lipsync.py base.mp4 audio out.mp4 [dur] : mouth-only lip sync with MuseTalk 1.5 on CPU, original audio kept
import sys, subprocess, time, math, json, numpy as np, cv2, torch, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from scipy.ndimage import gaussian_filter1d
from diffusers import AutoencoderKL, UNet2DConditionModel
from transformers import WhisperModel, WhisperFeatureExtractor
R='/tmp/claude-0/s/864491050138/scratchpad/'; W=R+'mt/w/'
base,audio,out=sys.argv[1:4]; dur=float(sys.argv[4]) if len(sys.argv)>4 else 1e9; FPS=25; torch.set_grad_enabled(False)
w,h=[int(v) for v in subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',base],capture_output=True,text=True).stdout.strip().strip(',').split(',')[:2]]
wav=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',audio,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
N=int(min(dur,len(wav)/16000)*FPS)
raw=subprocess.run(['ffmpeg','-v','error','-i',base,'-vf',f'fps={FPS}','-frames:v',str(N),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3); N=min(N,len(F))
# landmarks
det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=R+'mp/fl.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1))
L=np.full((N,478,2),np.nan)
for i in range(N):
    r=det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(F[i])),int(i*1000/FPS))
    if r.face_landmarks: L[i]=[(p.x*w,p.y*h) for p in r.face_landmarks[0]]
ok=~np.isnan(L[:,0,0]); print('faces %d/%d'%(ok.sum(),N))
idx=np.arange(N)
for a in range(478):
    for b in range(2): L[:,a,b]=np.interp(idx,idx[ok],L[ok,a,b])
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
mid=L[:,195,1]; bot=L[:,OVAL,1].max(1); x1=L[:,OVAL,0].min(1); x2=L[:,OVAL,0].max(1)
sm=lambda v:gaussian_filter1d(v,1.5,mode='nearest')
mid,bot,x1,x2=map(sm,(mid,bot,x1,x2)); top=mid-(bot-mid); bot=bot+10*(x2-x1)/256
B=np.stack([x1,top,x2,bot],1).round().astype(int); print('face px width %.0f'%(x2-x1).mean())
# audio features
fe=WhisperFeatureExtractor.from_pretrained(W+'whisper'); wh=WhisperModel.from_pretrained(W+'whisper').eval()
feats=[]
for s in range(0,len(wav),480000):
    x=fe(wav[s:s+480000],return_tensors='pt',sampling_rate=16000).input_features
    feats.append(torch.stack(tuple(wh.encoder(x,output_hidden_states=True).hidden_states),2))
A=torch.cat(feats,1)[:,:int(len(wav)/16000*50)]
A=torch.cat([torch.zeros_like(A[:,:4]),A,torch.zeros(1,24,*A.shape[2:])],1)
aud=torch.cat([A[:,i*2:i*2+10] for i in range(N)]).flatten(1,2)
pe=torch.zeros(50,384); p=torch.arange(50.)[:,None]; d=torch.exp(torch.arange(0,384,2).float()*(-math.log(10000.)/384)); pe[:,0::2]=torch.sin(p*d); pe[:,1::2]=torch.cos(p*d); aud=aud+pe
unet=UNet2DConditionModel(**json.load(open(W+'unet/musetalk.json'))); unet.load_state_dict(torch.load(W+'unet/unet.pth',map_location='cpu')); unet.eval()
vae=AutoencoderKL.from_pretrained(W+'vae').eval(); sf=vae.config.scaling_factor
unet=unet.to(torch.bfloat16).to(memory_format=torch.channels_last); vae=vae.to(torch.bfloat16).to(memory_format=torch.channels_last); aud=aud.to(torch.bfloat16)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-i',audio,'-map','0:v','-map','1:a','-t',str(N/FPS),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
t=time.time(); BS=4
for s in range(0,N,BS):
    ii=range(s,min(N,s+BS)); cr=[]
    for i in ii:
        a,b,c,e=B[i]; cr.append(cv2.resize(F[i][max(0,b):e,max(0,a):c],(256,256),interpolation=cv2.INTER_LANCZOS4))
    x=torch.from_numpy(np.stack(cr)).permute(0,3,1,2).float()/255; x=x.to(torch.bfloat16); m=x.clone(); m[:,:,128:]=0
    z=torch.cat([vae.encode(v*2-1).latent_dist.mode()*sf for v in (m,x)],1)
    y=vae.decode(unet(z,torch.tensor([0]),encoder_hidden_states=aud[s:s+len(cr)]).sample/sf).sample
    y=((y/2+.5).clamp(0,1)*255).permute(0,2,3,1).float().numpy()
    for k,i in enumerate(ii):
        a,b,c,e=B[i]; fr=F[i].astype(np.float32).copy(); a0,b0=max(0,a),max(0,b)
        patch=cv2.resize(y[k],(c-a0,e-b0),interpolation=cv2.INTER_LANCZOS4)
        mk=np.zeros((h,w),np.float32); cv2.fillPoly(mk,[L[i][OVAL].round().astype(np.int32)],1)
        mk[:int(mid[i]+0.12*(bot[i]-mid[i]))]=0; q=int((c-a)*0.07)|1
        mk=cv2.GaussianBlur(cv2.erode(mk,np.ones((q,q))),(q*2+1,q*2+1),0)[b0:e,a0:c,None]
        fr[b0:e,a0:c]=fr[b0:e,a0:c]*(1-mk)+patch.clip(0,255)*mk; enc.stdin.write(fr.round().astype(np.uint8).tobytes())
    if s in (0,20): print('frames %d, %.2fs/frame'%(s+len(cr),(time.time()-t)/(s+len(cr))),flush=True)
enc.stdin.close(); enc.wait(); print('done %.0fs'%(time.time()-t))
