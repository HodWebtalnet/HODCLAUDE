# label.py : puts the client's real label print (ref/powder1.png) on the jar through the take. Tracked, occlusion-aware.
import cv2,sys,subprocess,numpy as np
W,H=1080,1920; f32=np.float32
c=cv2.VideoCapture('v3/clips/take.mp4'); F=[]
while 1:
    ok,i=c.read()
    if not ok:break
    F.append(i)
R=F[480].copy(); bx=(60,940,380,1250)                                   # reference frame, jar box (x0,y0,x1,y1)
P=cv2.imread('ref/powder1.png'); k=1500/1040; px0,py0,px1,py1=[int(v*k) for v in (190,535,640,760)]; Q=P[py0:py1,px0:px1]
sc=.5; q=cv2.resize(Q,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); r=R[bx[1]:bx[3],bx[0]:bx[2]]; up=3; ru=cv2.resize(r,None,fx=up,fy=up,interpolation=3)
s=cv2.SIFT_create(contrastThreshold=.01); qu=cv2.resize(Q,None,fx=1.2,fy=1.2,interpolation=3); ka,da=s.detectAndCompute(cv2.cvtColor(qu,6),None); kb,db=s.detectAndCompute(cv2.cvtColor(ru,6),None)
m=[a for a,b in cv2.BFMatcher().knnMatch(da,db,k=2) if a.distance<.8*b.distance]
A=f32([ka[x.queryIdx].pt for x in m])/1.2; B=f32([kb[x.trainIdx].pt for x in m])/up
Hm,inl=cv2.findHomography(A,B,cv2.RANSAC,2.0); print('matches',len(m),'inliers',int(inl.sum()))
T=f32([[1,0,bx[0]],[0,1,bx[1]],[0,0,1]])@Hm; w=cv2.warpPerspective(cv2.GaussianBlur(Q,(0,0),1.6),T.astype(np.float64),(W,H),flags=cv2.INTER_AREA)
# print zones in photo coords (1040 scale): Hebrew subtitle, bottom claims line
M=np.zeros(Q.shape[:2],np.uint8)
for x0,y0,x1,y1 in [(262,633,512,658),(262,694,532,718)]: cv2.rectangle(M,(int(x0*k)-px0,int(y0*k)-py0),(int(x1*k)-px0,int(y1*k)-py0),255,-1)
mw=cv2.GaussianBlur(cv2.warpPerspective(M,T.astype(np.float64),(W,H)),(0,0),1.5).astype(f32)[...,None]/255
cv2.imwrite(sys.argv[1]+'/lb0.png',cv2.resize(np.hstack([R[bx[1]:bx[3],bx[0]:bx[2]],w[bx[1]:bx[3],bx[0]:bx[2]]]),None,fx=3,fy=3))
Rf,wf=R.astype(f32),w.astype(f32); z=mw[...,0]>.5
def match(a,b):   # a -> tone of b using medians of the bright label ground and the dark ink
    o=a.copy()
    for ch in range(3):
        hi,HI=np.percentile(a[z][:,ch],75),np.percentile(b[z][:,ch],75); lo,LO=np.percentile(a[z][:,ch],4),np.percentile(b[z][:,ch],4); o[...,ch]=(a[...,ch]-lo)*(HI-LO)/(hi-lo+1e-3)+LO
    return o
CL=lambda x:cv2.morphologyEx(np.clip(x,0,255).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
gr=lambda x:cv2.GaussianBlur(CL(x),(0,0),3).astype(f32)+1
ratio=np.clip((wf/gr(wf))[...,1:2],0,1); ink=np.clip((1-ratio)*2.1-.05,0,1); dark=np.float32([40,58,22])  # B,G,R of the word mankai in the footage
wm=gr(Rf)*(1-ink)+dark*ink
N=Rf*(1-mw)+wm*mw
# emblem and green side panel: only their light ink comes from the photo, on the footage's own dark ground
def light(cx,cy,mask,dy,cols):
    global N
    o=N[bx[1]:bx[3],bx[0]:bx[2]]; src=np.roll(wf[bx[1]:bx[3],bx[0]:bx[2]],dy,0)[...,2]; zz=mask>.5
    lo,hi=np.percentile(src[zz],[45,98.5]); al=np.clip((src-lo)/(hi-lo+1e-3)*1.1-.05,0,1)[...,None]
    gd=np.percentile(o[zz],22,axis=0); m3=cv2.GaussianBlur(mask,(0,0),.9)[...,None]; o[:]=o*(1-m3)+(gd*(1-al)+cols*al)*m3
yy,xx=np.mgrid[:bx[3]-bx[1],:bx[2]-bx[0]]; col=np.zeros((bx[3]-bx[1],bx[2]-bx[0],3),f32)+f32([196,212,204])
light(0,0,((((xx-247)/7.5)**2+((yy-173)/16.5)**2)<1).astype(f32),-4,col)
col[196:238]=f32([70,205,170]); light(0,0,((xx>=43)&(xx<=68)&(yy>=145)&(yy<=250-(68-xx)*.35)).astype(f32),0,col)
X0,Y0,X1,Y1=bx; crop=lambda i:i[Y0:Y1,X0:X1]
from scipy.interpolate import PchipInterpolator as PI
xs=np.arange(320); top=PI([33,72,133,200,247,291],[123,143,149,146,136,117])(xs); bot=PI([36,74,133,200,247,291],[233,252,260,258,251,230])(xs)
yy,xx=np.mgrid[:Y1-Y0,:320]; lab=((xx>=34)&(xx<=290)&(yy>=top[xx])&(yy<=bot[xx])).astype(np.uint8)
face=cv2.GaussianBlur(cv2.erode(lab,np.ones((5,5),np.uint8)).astype(f32),(0,0),1.2)
Nc=crop(N).astype(f32); vis=Nc*(1-face[...,None]*.0); vis=np.hstack([Nc,Nc*face[...,None]]); cv2.imwrite(sys.argv[1]+'/lb1.png',cv2.resize(np.clip(vis,0,255).astype(np.uint8),None,fx=3,fy=3,interpolation=3))
if len(sys.argv)<3: sys.exit()
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,6),(0,0),1).astype(f32)
em=np.zeros(lab.shape,np.uint8); em[12:290,12:310]=255; em[cv2.erode(lab,np.ones((9,9),np.uint8))>0]=0     # align on jar and label edges, never on the lettering
rg=g(crop(R)); TR={}
for t in range(405,len(F)):
    try: cc,M2=cv2.findTransformECC(rg,g(crop(F[t])),TR.get(t-1,(0,np.eye(2,3,dtype=f32)))[1].copy(),cv2.MOTION_AFFINE,(3,60,1e-5),em,5)
    except cv2.error: cc,M2=0,None
    if cc>.93: TR[t]=(cc,M2)
ts=sorted(TR); Ms=np.array([TR[t][1] for t in ts]); print('tracked',len(ts),'from',ts[0],'corner shift range',np.round(np.ptp(Ms[:,:,2],0),1),'scale',np.round([Ms[:,0,0].min(),Ms[:,0,0].max(),Ms[:,1,1].min(),Ms[:,1,1].max()],3))
from scipy.ndimage import gaussian_filter1d
D=np.array([np.interp(range(len(F)),ts,Ms[:,i,j]) for i in range(2) for j in range(3)]).T; D=gaussian_filter1d(D,1.2,axis=0).reshape(-1,2,3).astype(f32)
Zp=np.zeros((Y1-Y0,X1-X0),bool); Zp[118:258,30:74]=1; Ze=np.zeros_like(Zp); Ze[145:200,228:268]=1
def vis(c0,G,Gn):       # 1 where the label itself is seen: green beats blue and red there, cloth, skin and steel fail
    t=lambda i:np.minimum(np.clip((i[...,1]-i[...,0]-10)/14,0,1),np.clip((i[...,1]-i[...,2]+22)/14,0,1)).astype(np.float32)
    q=t(cv2.GaussianBlur(G,(0,0),1)); q=np.where(Zp,cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((21,21))),q); q=np.where(Ze,cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((5,29))),q)
    d=np.clip((60-cv2.GaussianBlur(np.abs(G-Gn).mean(2),(0,0),3))/16,0,1); q=np.where(Zp|Ze,q,np.minimum(q,d))
    return cv2.GaussianBlur(cv2.erode(q.astype(np.float32),np.ones((3,3))),(0,0),1.2)
low=lambda x,s=9:cv2.GaussianBlur(x,(0,0),s); used=[]
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','9','-preset','veryfast','-pix_fmt','yuv420p','-g','15','v3/clips/take_l.mp4'],stdin=subprocess.PIPE)
for t,f in enumerate(F):
    if t>=405:
        c0=crop(f).astype(f32); sz=(X1-X0,Y1-Y0); wa=lambda a:cv2.warpAffine(a,D[t],sz,flags=1,borderMode=cv2.BORDER_REPLICATE)
        n,fa=wa(Nc),wa(face); G,Gn=CL(c0).astype(f32),CL(n).astype(f32)
        v=vis(c0,G,Gn)
        if 684<=t<=706:       # the spoon crosses the label: keep every pixel that differs from the still label
            df=cv2.GaussianBlur(np.abs(c0-wa(crop(R).astype(f32))).mean(2),(0,0),1.5); v=v*(1-cv2.GaussianBlur(cv2.dilate(np.clip((df-13)/8,0,1),np.ones((13,13))),(0,0),2))
        a=v*fa; used.append(a.sum()/fa.sum())
        w=(fa*v)[...,None]+1e-3; gain=np.clip(low(G*w)/(low(Gn*w)+1e-3),.6,1.5); gain[...]=gain if gain.ndim==3 else gain[...,None]
        f=f.copy(); f[Y0:Y1,X0:X1]=np.clip(c0*(1-a[...,None])+n*gain*a[...,None],0,255).astype(np.uint8)
    e.stdin.write(f.tobytes())
e.stdin.close();e.wait(); print('coverage',[(405+i,round(float(u),2)) for i,u in enumerate(used) if i<45 or u<.97][:70])
