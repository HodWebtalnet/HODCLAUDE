# prep.py : lock the glass, restore the real jar label, output 1080x1920 clips/<name>_fx.mp4
import cv2,sys,subprocess,numpy as np
W,H,Z=1080,1920,1.05; BM=14                                  # zoom crops the chin off the top; 14 px spare below
def rd(f,a=0,b=None):
    c=cv2.VideoCapture(f);o=[]
    while 1:
        ok,i=c.read()
        if not ok:break
        o.append(cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4))
    return o[a:b]
st=lambda n:cv2.resize(cv2.imread(f'stills/{n}.png'),(W,H),interpolation=cv2.INTER_AREA)
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),1).astype(np.float32)
def edge(i): a=g(i); return cv2.magnitude(cv2.Sobel(a,5,1,0),cv2.Sobel(a,5,0,1))
def ecc(T,I,box,init=(0,0),fn=g):
    x0,y0,x1,y1=box; M=np.float32([[1,0,init[0]],[0,1,init[1]]])
    _,M=cv2.findTransformECC(fn(T)[y0:y1,x0:x1],fn(I)[y0:y1,x0:x1],M,cv2.MOTION_TRANSLATION,(3,80,1e-5),None,5); return M[0,2],M[1,2]
RIM,JAR=(355,750,735,960),(110,470,372,840)
JOBS={'c0':(['c0'],'D'),'c1':(['c1'],'P1'),'c2':(['c2'],'P2'),'c3':(['c3'],'P3'),'c4':(['c4'],'P4a'),'k6':(['k6'],'D'),'k7':([('k7',0,66),('k7c',0,None)],'D'),'k8':(['k8'],'PH3_f')}
D=st('D_label'); m=np.zeros((H,W),np.float32); m[593:845,120:369]=1; m=cv2.GaussianBlur(m,(0,0),3.5)[...,None]
for n in sys.argv[1:]:
    src,still=JOBS[n]; S=st(still); fr=[]
    for s in src: fr+=rd(f'clips/{s}.mp4') if isinstance(s,str) else rd(f'clips/{s[0]}.mp4',s[1],s[2])
    desk=still=='D'; off=(0,0)
    if n in('c2','c3','c4'): off=ecc(st('P1'),S,(330,740,750,1250),fn=edge)
    t=[];p=(0,0)
    for f in fr:
        if n=='k8': p=(0,0)
        else: p=ecc(S,f,(100,480,380,860) if desk else RIM,p)
        t.append(p)
    t=np.array(t)
    if desk: t=np.repeat(np.median(t,0)[None],len(t),0) if abs(t-np.median(t,0)).max()<1 else t
    k=np.exp(-np.arange(-4,5)**2/6.);k/=k.sum(); ts=np.stack([np.convolve(np.pad(t[:,j],4,'edge'),k,'valid') for j in(0,1)],1)
    print(n,len(fr),'still->P1',np.round(off,1),'drift',np.round(np.ptp(t,axis=0),1),'residual %.2f'%abs(t-ts).max(),flush=True)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',f'clips/{n}_fx.mp4'],stdin=subprocess.PIPE)
    ox,oy=(W-W/Z)/2,H-H/Z-BM
    for f,(dx,dy) in zip(fr,ts):
        if desk:   # put the still's jar at the clip's jar position
            sh=np.float32([[1,0,dx],[0,1,dy]]); J=cv2.warpAffine(D,sh,(W,H)); mm=cv2.warpAffine(m,sh,(W,H))[...,None]
            a=f.astype(np.float32); f=np.clip(a*(1-mm)+J*mm,0,255).astype(np.uint8)
        if n=='k8':   # match the drink to the other shots (green pixels only)
            q=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); w=np.clip((-q[...,1]-7)/8,0,1)*np.clip((q[...,2]-15)/10,0,1); w=cv2.GaussianBlur(w,(0,0),1.5)[...,None]
            f=np.clip(cv2.cvtColor(q+w*np.float32([-11.2, 1.4, 0.5]),cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
        A=np.float32([[1/Z,0,ox+dx+off[0]],[0,1/Z,oy+dy+off[1]]])
        e.stdin.write(cv2.warpAffine(f,A,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).tobytes())
    e.stdin.close();e.wait()
