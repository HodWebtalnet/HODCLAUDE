# warp.py gen.mp4 orig_audio out.mp4 : retime gen video so its speech lines up with the original recording
import sys, subprocess, numpy as np, librosa
from scipy.ndimage import gaussian_filter1d
gen,orig,out=sys.argv[1:4]; SR=16000; HOP=160
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def feat(x):
    m=librosa.feature.mfcc(y=x,sr=SR,n_mfcc=20,hop_length=HOP,n_fft=400,n_mels=40)
    m=(m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6); return np.vstack([m,librosa.feature.delta(m)])
xg,xo=rd(gen),rd(orig)
gt=librosa.effects.trim(xg,top_db=32)[1]; ot=librosa.effects.trim(xo,top_db=32)[1]
g,o=feat(xg[gt[0]:gt[1]]),feat(xo[ot[0]:ot[1]])
D,wp=librosa.sequence.dtw(X=o,Y=g,metric='cosine',step_sizes_sigma=np.array([[1,1],[1,2],[2,1],[1,3]]),weights_add=np.array([0,0,0,0]),weights_mul=np.array([1,1.5,1.5,2])); wp=wp[::-1]
u,ix=np.unique(wp[:,0],return_index=True); to=np.arange(o.shape[1]); tg=np.interp(to,u,wp[ix,1])
tg=np.maximum.accumulate(gaussian_filter1d(tg,8,mode='nearest'))
print('mean cost %.3f'%(D[-1,-1]/len(wp)),'gen span %.2f-%.2f'%(tg[0]/100,tg[-1]/100))
fps=30; n=int(len(xo)/SR*fps); T=np.arange(n)/fps-ot[0]/SR; src=np.interp(T*100,to,tg)/100+np.minimum(T,0)+np.maximum(T-to[-1]/100,0)+gt[0]/SR
sp=gaussian_filter1d(np.gradient(src)*fps,3); print('speed min %.2f median %.2f max %.2f'%(sp.min(),np.median(sp),sp.max()))
W,H=[int(v) for v in subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',gen],capture_output=True,text=True).stdout.strip().strip(',').split(',')[:2]]
raw=subprocess.run(['ffmpeg','-v','error','-i',gen,'-vf','fps=24','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); idx=np.clip(np.round(src*24).astype(int),0,len(F)-1)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',orig,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in idx: p.stdin.write(F[i].tobytes())
p.stdin.close(); p.wait()
