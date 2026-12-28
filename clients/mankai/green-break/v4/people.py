# people.py : four people, glass locked on one spot, clean match cuts on the beat (3.75 s each). usage: people.py  -> v4/clips/people.mp4 (15.0 s)
import cv2,subprocess,numpy as np
f32=np.float32; W,H=1080,1920; C=(540,959); X=0; S=[('A',5,113),('B2',5,112),('C',5,113),('D',5,112)]; ZM={'D':1.12}
G=lambda i:cv2.GaussianBlur(cv2.cvtColor(cv2.resize(i,(W//2,H//2),interpolation=3),6),(0,0),1.5).astype(f32)
def rd(n):
    c=cv2.VideoCapture(f'v4/clips/{n}.mp4'); o=[]
    while 1:
        ok,i=c.read()
        if not ok:break
        o.append(i)
    return o
out=[]; tail=[]
for k,(n,a,d) in enumerate(S):
    F=rd(n); x=X if k<len(S)-1 else 0; F0=F[0]; F=F[a:a+d+x]; r=G(F0)[380:585,195:345]     # window around the glass
    M=np.eye(2,3,dtype=f32); T=[]
    for i in F:
        try: cc,M=cv2.findTransformECC(r,G(i)[330:640,130:410],(M if T else f32([[1,0,65],[0,1,50]])),cv2.MOTION_AFFINE,(3,40,1e-4),None,5)
        except cv2.error: pass
        T.append(M.copy())
    T=np.array(T); sc=np.sqrt(np.abs(T[:,0,0]*T[:,1,1]-T[:,0,1]*T[:,1,0])); ctr=np.array([m[:,:2]@[75,102]+m[:,2] for m in T])*2+[260,660]     # glass centre in clip pixels
    from scipy.ndimage import gaussian_filter1d as gf
    q=8 if n=='B2' else 45; sc,ctr=gf(sc,q,mode='nearest'),gf(ctr,q,axis=0,mode='nearest')      # B2 is held firmly, the others only lose slow drift
    print(n,len(F),'scale %.3f..%.3f'%(sc.min(),sc.max()),'drift',np.ptp(ctr,0).round())
    R=[]
    for j,i in enumerate(F):
        z=ZM.get(n,1.06)/sc[j]; z=max(z,C[0]/ctr[j,0],(W-C[0])/(W-ctr[j,0]),C[1]/ctr[j,1],(H-C[1])/(H-ctr[j,1])); R.append(cv2.warpAffine(i,f32([[z,0,C[0]-z*ctr[j,0]],[0,z,C[1]-z*ctr[j,1]]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
    for j in range(len(tail)): t=(j+1)/(X+1); t=t*t*(3-2*t); R[j]=cv2.addWeighted(tail[j],1-t,R[j],t,0)
    tail=R[d:] if x else []; out+=R[:d]
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','9','-preset','veryfast','-pix_fmt','yuv420p','v4/clips/people.mp4'],stdin=subprocess.PIPE)
for i in out: e.stdin.write(i.tobytes())
e.stdin.close();e.wait(); print('frames',len(out))
