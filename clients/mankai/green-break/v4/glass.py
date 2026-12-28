# glass.py in.mp4 key.png out.mp4 [stills t,t..] : lays a real window reflection on the phone's cover glass. Tracked; it slides against the phone's motion.
import cv2,sys,subprocess,numpy as np
from scipy.ndimage import gaussian_filter1d
f32=np.float32; W,H=1080,1920; s=1080/700
Z=1.04; Q=f32([[293,430],[602.5,417],[662,1084],[349,1105]])*s*Z-f32([(W*Z-W)/2,H*Z-H])
c=cv2.VideoCapture(sys.argv[1]); fps=c.get(5); F=[]
while 1:
    ok,i=c.read()
    if not ok:break
    F.append(i)
# the phone used to fade in over the 6-frame join: show it solid from its first frame
def rd(p):
    c=cv2.VideoCapture(p); o=[]
    while 1:
        k,i=c.read()
        if not k:return o
        o.append(i)
PR=rd('v3/clips/PRk.mp4')[::-1][32:38]; MZ=f32([[1/Z,0,(W-W/Z)/2],[0,1/Z,H-H/Z]]); wm=np.zeros((H,W),f32); wm[1180:,420:]=1; wm=cv2.GaussianBlur(wm,(0,0),25)[...,None]
for j in range(6): F[750+j]=(F[750+j]*(1-wm)+cv2.warpAffine(PR[j],MZ,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)*wm).astype(np.uint8)
A0=750; HEAD=F[:A0]; F=F[A0:]; key=F[60]
m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,Q.astype(int),255); cv2.fillConvexPoly(m,(f32([[395,960],[700,960],[700,1200],[395,1200]])*s*Z-f32([21.6,76.8])).astype(int),0)
sf=cv2.SIFT_create(3000,contrastThreshold=.015); G=lambda i:cv2.cvtColor(i,6); ka,da=sf.detectAndCompute(G(key),m)
R=[None]*len(F); prev=None
for t,i in enumerate(F):          # similarity transform of the phone against the key frame
    kb,db=sf.detectAndCompute(G(i),None)
    if db is None: continue
    mm=[a for a,b in cv2.BFMatcher().knnMatch(da,db,k=2) if a.distance<.78*b.distance]
    if len(mm)<8: continue
    A,inl=cv2.estimateAffinePartial2D(f32([ka[x.queryIdx].pt for x in mm]),f32([kb[x.trainIdx].pt for x in mm]),method=cv2.RANSAC,ransacReprojThreshold=4)
    if A is not None and inl.sum()>=10 and .85<np.hypot(A[0,0],A[1,0])<1.15: R[t]=(A,int(inl.sum()))
ok=[t for t in range(len(F)) if R[t]]; P=np.array([R[t][0].ravel() for t in ok]); al=np.arange(len(F))
D=np.stack([np.interp(al,ok,P[:,j]) for j in range(6)],1)
if ok[0]>0:      # before the first lock the phone is still entering: run the entry speed backwards
    v=(P[4]-P[0])/(ok[4]-ok[0])
    for t in range(ok[0]): D[t]=P[0]-v*(ok[0]-t)
if 0:                # phone leaves the frame: go on with the last speed
    v=(P[-1]-P[-4])/(ok[-1]-ok[-4]); 
    for t in range(ok[-1]+1,len(F)): D[t]=P[-1]+v*(t-ok[-1])
D=gaussian_filter1d(D,.8,axis=0).reshape(-1,2,3); ctr=np.append(Q.mean(0),1); pos=(D@ctr); rot=np.degrees(np.arctan2(D[:,1,0],D[:,0,0])); print('tracked',len(ok),'/',len(F),'first',ok[0],'inliers min',min(R[t][1] for t in ok),'travel',np.ptp(pos,0).round(),'rot',np.ptp(rot).round(1))
u=3; pw,ph=320*u,680*u; rf=cv2.imread('v4/stills/RF.png').astype(f32); rf=cv2.resize(rf,(int(pw*1.9),int(pw*1.9*rf.shape[0]/rf.shape[1])),interpolation=cv2.INTER_AREA); rf=cv2.GaussianBlur(rf,(0,0),2.2); rf=np.clip(rf-9,0,255)
face=np.zeros((ph,pw),f32); r=46*u; q=6*u; cv2.rectangle(face,(q+r,q),(pw-q-r,ph-q),1,-1); cv2.rectangle(face,(q,q+r),(pw-q,ph-q-r),1,-1)
for x in (q+r,pw-q-r):
    for y in (q+r,ph-q-r): cv2.circle(face,(x,y),r,1,-1)
face=cv2.GaussianBlur(face,(0,0),2.5)
yy=np.linspace(0,1,ph)[:,None]; fade=np.clip((.80-yy)/.14,0,1).astype(f32); HQ=cv2.getPerspectiveTransform(f32([[0,0],[pw,0],[pw,ph],[0,ph]]),Q)
lin=lambda x:(np.clip(x,0,255)/255)**2.2; still=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None; o=[]
e=None if still else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','9','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE)
for t in ([min(int(x*fps),len(F)-1) for x in still] if still else range(len(F))):
    if not still and t==0:
        for h in HEAD[426:]: e.stdin.write(h.tobytes())
    f=F[t]; M=np.vstack([D[t],[0,0,1]]); dx,dy=pos[t]-Q.mean(0)
    # a mirror image far behind the glass: moves ~3x against the phone, plus a strong shift with tilt and a slow sway
    ox=pw*.20+u*(dx*.55+rot[t]*16+9*np.sin((t-60)/fps*1.7)); oy=pw*.10+u*(dy*.45+6*np.sin((t-60)/fps*1.15))
    T=f32([[1,0,-ox],[0,1,-oy]]); tex=cv2.warpAffine(rf,T,(pw,ph),flags=1,borderMode=cv2.BORDER_REPLICATE); a=face*fade
    HH=M@HQ; tx=cv2.warpPerspective(tex*a[...,None],HH,(W,H),flags=cv2.INTER_AREA); fa=cv2.warpPerspective(face,HH,(W,H),flags=cv2.INTER_AREA)[...,None]
    # skin (fingers in front of the glass) gets no reflection
    b=cv2.GaussianBlur(f,(0,0),2).astype(f32); skin=np.clip((b[...,2]-b[...,0]-52)/20,0,1)*np.clip((b[...,2]-b[...,1]-22)/14,0,1); edge=cv2.dilate(skin,np.ones((5,5))); tx*=(1-cv2.GaussianBlur(edge,(0,0),1.5)*(np.indices((H,W))[0]>0))[...,None]
    y=lin(f)*(1-.06*fa)+lin(tx)*.60; g=np.clip(y,0,1)**(1/2.2)*255; g=np.where(fa>.002,g,f).astype(np.uint8)
    if still: o.append(g[560:1780,360:1080])
    else: e.stdin.write(g.tobytes())
if still: cv2.imwrite(sys.argv[3],cv2.resize(np.hstack(o),None,fx=.85,fy=.85,interpolation=3))
else: e.stdin.close();e.wait()
