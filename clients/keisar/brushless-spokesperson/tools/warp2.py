# warp2.py gen.mp4 orig.wav out.mp4 [lam] [sig]: retime gen so its LIPS match the original voice (SyncNet embedding DTW, MFCC alignment as prior)
import sys, subprocess, numpy as np, librosa, runpy
from scipy.ndimage import gaussian_filter1d, zoom
gen,orig,out=sys.argv[1:4]; band=float(sys.argv[4]) if len(sys.argv)>4 else .5; sig=float(sys.argv[5]) if len(sys.argv)>5 else 3
av=sys.argv; sys.argv=['snet',gen,orig,'0','60']; sys.path.insert(0,'/tmp/claude-0/s/864491050138/scratchpad/tools'); G=runpy.run_path('/tmp/claude-0/s/864491050138/scratchpad/tools/snet.py'); V=G['V'].numpy(); A=G['A'].numpy(); A=np.r_[A[1:],A[-1:]]; F=G['F'][...,::-1]
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def feat(x):
    m=librosa.feature.mfcc(y=x,sr=16000,n_mfcc=20,hop_length=160,n_fft=400,n_mels=40); m=(m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6); return np.vstack([m,librosa.feature.delta(m)])
xg,xo=rd(gen),rd(orig); gt=librosa.effects.trim(xg,top_db=32)[1]/16000; ot=librosa.effects.trim(xo,top_db=32)[1]/16000
SS=np.array([[1,1],[1,2],[2,1]])
_,wp=librosa.sequence.dtw(X=feat(xo[int(ot[0]*16000):int(ot[1]*16000)]),Y=feat(xg[int(gt[0]*16000):int(gt[1]*16000)]),metric='cosine',step_sizes_sigma=SS); wp=wp[::-1]
u,ix=np.unique(wp[:,0],return_index=True)
prior=lambda T:np.interp(T-ot[0],u/100,wp[ix,1]/100)+gt[0]+np.minimum(T-ot[0],0)+np.maximum(T-ot[1],0)
na,nv=len(A),len(V); D=np.sqrt(((A[:,None]-V[None])**2).sum(-1)); D=np.minimum(D,16)
R=4; tA=np.arange(na*R)/(25*R); tV=np.arange(nv*R)/(25*R); D=zoom(D,(R,R),order=1)[:len(tA),:len(tV)]   # 100Hz grid
P=prior(tA); off=np.abs(tV[None]-P[:,None]); D=D-D.min(); D=D+2*(off/band)**2; D[off>2*band]=1e3
C=np.full_like(D,np.inf); B=np.zeros(D.shape,int); C[0]=np.where(off[0]<band,D[0],np.inf); ST=[0,1,2,3]  # per 10ms audio advance 0..3 video ticks
W=[1.5,0,.6,2.]
for i in range(1,len(D)):
    c=np.stack([np.r_[np.full(s,np.inf),C[i-1][:len(tV)-s]]+W[s] for s in ST]); B[i]=c.argmin(0); C[i]=c.min(0)+D[i]
j=int(C[-1].argmin()); path=[j]
for i in range(len(D)-1,0,-1): j-=ST[B[i][j]]; path.append(j)
tg=gaussian_filter1d(tV[np.array(path[::-1])],sig*4,mode='nearest')
fps=25; n=int(len(xo)/16000*fps); T=np.arange(n)/fps; src=np.interp(T,tA,tg)+np.maximum(T-tA[-1],0); idx=np.clip(np.round(src*25).astype(int),0,len(F)-1)
sp=np.gradient(gaussian_filter1d(src,2))*fps; print('speed 5%% %.2f median %.2f 95%% %.2f; repeated frames %d/%d'%(*np.percentile(sp,[5,50,95]),(np.diff(idx)==0).sum(),n))

# render at true fractional times: optical-flow interpolation between neighbouring source frames
import cv2
from concurrent.futures import ThreadPoolExecutor
raw=subprocess.run(['ffmpeg','-v','error','-i',gen,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; h,w=F.shape[1:3]; H=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3); sfps=24
gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); g=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),(w//2,h//2))
def fr(t):
    x=np.clip(t*sfps,0,len(H)-1.001); i=int(x); q=np.float32(x-i)
    if q<.04: return H[i]
    if q>.96: return H[i+1]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); A0,B0=g(H[i]),g(H[i+1])
    f=cv2.resize(d.calc(A0,B0,None),(w,h))*2; b=cv2.resize(d.calc(B0,A0,None),(w,h))*2
    P=cv2.remap(H[i],gx-q*f[...,0],gy-q*f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(H[i+1],gx-(1-q)*b[...,0],gy-(1-q)*b[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return P if q<.5 and np.abs(P.astype(int)-Q).mean()>12 else cv2.addWeighted(P,float(1-q),Q,float(q),0)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',orig,'-map','0:v','-map','1:a','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(3) as ex:
    for o in ex.map(fr,src): p.stdin.write(np.ascontiguousarray(o).tobytes())
p.stdin.close(); p.wait()
