# hand tremor of clips: jit.py a.mp4 ... -> high-frequency hand motion (px) and slow drift
import cv2,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from concurrent.futures import ThreadPoolExecutor
def one(fn):
    c=cv2.VideoCapture(fn);F=[]
    while 1:
        ok,i=c.read()
        if not ok:break
        i=cv2.resize(i,(1080,1920)) if i.shape[1]!=1080 else i; F.append(cv2.cvtColor(i,6))
    m=np.zeros_like(F[0]);m[840:1220,230:560]=255; p=x0=cv2.goodFeaturesToTrack(F[0],150,.01,8,mask=m);T=[(0,0)]
    for a,b in zip(F,F[1:]): p=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(31,31))[0];T.append(np.median((p-x0)[:,0],0))
    T=np.array(T); r=T-gf(T,8,axis=0); v=np.diff(T,axis=0)
    return f'{fn} n={len(F)} tremor rms {r.std(0).round(2)} max {np.abs(r).max(0).round(1)} step max {np.abs(v).max(0).round(1)} range {np.ptp(T,0).round()}'
for s in ThreadPoolExecutor(3).map(one,sys.argv[1:]): print(s)
