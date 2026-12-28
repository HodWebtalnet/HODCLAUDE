# Mankai "green pause" v2: person slides + in-between scenes, one glass on one spot, steady hands, end card. 24 fps, 120 BPM (12 frames a beat).
# usage: python3 -I edit2.py <fonts_dir> <logo.png> <out.mp4>
import cv2,sys,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter1d as gf
from PIL import Image,ImageDraw,ImageFont
FD,LOGO,OUT=sys.argv[1:4]; W,H,FPS=1080,1920,24; GREEN,LIME,WHITE=(0,67,18),(193,249,110),(255,255,255); f32=np.float32; Z=1.022
SEG=[('e1',40,48,0),('j1',32,48,None),('e2',42,48,1),('j2',42,48,None),('e3',42,48,2),('j3',12,48,None),('e4',42,48,3),('j4',21,72,None),('e5',24,72,4)]   # clip, first frame, frames, caption
CAPS=[(250,[("הפסקה ירוקה",124),("באמצע היום.",124)]),(262,[("בין פגישה לפגישה.",116)]),(262,[("רגע לפני שהילדים חוזרים.",92)]),
      (262,[("כשהבצק תופח.",124)]),(204,[("כוס מים, כפית מנקאי,",84),("וכמה רגעים שהם רק שלכם.",76,"mark")])]
CARD=[("אז רגע לפני המשימה הבאה,",96,WHITE),("עוצרים?",150,LIME)]; NC=72
yy,xx=np.mgrid[0:H,0:W].astype(f32)
liq=lambda i:np.mean(cv2.cvtColor(i[860:1130,640:715],cv2.COLOR_BGR2HSV)[...,2])
def pic(s):
    k,a,n,cap=s; c=cv2.VideoCapture(f'clips/{k}.mp4'); F=[c.read()[1] for _ in range(a+n)]; V=liq(F[a+n//2]); person=k[0]=='e'
    if person:
        g=[cv2.cvtColor(i,6) for i in F]; m=np.zeros_like(g[0]); m[840:1220,230:560]=255; p=x0=cv2.goodFeaturesToTrack(g[0],150,.01,8,mask=m); T=[(0,0)]
        for u,v in zip(g,g[1:]): p=cv2.calcOpticalFlowPyrLK(u,v,p,None,winSize=(31,31))[0]; T.append(np.median((p-x0)[:,0],0))
        T=np.array(T)[a:]; S=gf(T,14,axis=0,mode='nearest'); mu=S.mean(0)
    else: T=S=np.zeros((n,2)); mu=np.zeros(2)
    mu=np.clip(mu,[-11,-20],[11,20]); w=np.exp(-(np.clip(np.hypot((xx-440)/330,(yy-960)/330)-.75,0,None)/.35)**2).astype(f32)
    bx=f32((xx-W/2)/Z+W/2+mu[0]); by=f32((yy-H/2)/Z+H/2+mu[1]); wb=cv2.remap(w,bx,by,1)
    gain=1 if k=='j4' else .8 if k=='j1' else float(np.clip(REF/max(V,1),.62,1.0)); print(k,'mean',mu.round(1),'tremor removed %.1f px'%np.abs(T-S).max(),'liquid V',V,'gain %.2f'%gain,flush=True); R=[]
    box=cv2.GaussianBlur(((xx>380)&(xx<750)&(yy>800)&(yy<1190)).astype(f32),(0,0),6)
    for j in range(n):
        i=F[a+j]
        if gain<.97:
            h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV); q=((h[...,0]>36)&(h[...,0]<80)&(h[...,1]>95)).astype(f32); q=cv2.GaussianBlur(q,(0,0),2.5)*box; i=np.clip(i*(1-q*(1-gain))[...,None],0,255).astype(np.uint8)
        R.append(cv2.remap(i,bx-wb*f32(S[j][0]-T[j][0]),by-wb*f32(S[j][1]-T[j][1]),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
    return R
ft=lambda z:ImageFont.truetype(f'{FD}/Manhattan-650.ttf',z)
def put(d,t,z,y,h,fill,pad=0,bg=None):
    f=ft(z); b=d.textbbox((0,0),t,font=f,direction='rtl',language='he',anchor='ls'); w=b[2]-b[0]+pad; assert w<960,(t,w)
    if bg: d.rounded_rectangle([(W-w)/2,y,(W+w)/2,y+h],h//2,fill=bg)
    d.text((W/2-(b[0]+b[2])/2,y+h/2-(b[1]+b[3])/2),t,font=f,fill=fill,direction='rtl',language='he',anchor='ls')
def cap(i):
    L=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(L); y,ls=CAPS[i]
    for t,z,*fl in ls: h=int(z*1.05+30); put(d,t,z,y,h,LIME if fl else GREEN,72,(0,67,18,240) if fl else (255,255,255,240)); y+=h+14
    return L
def card():
    A=Image.new('RGB',(W,H),GREEN); g=Image.open(LOGO).convert('RGBA'); g=g.crop(g.getbbox()); g=g.resize((300,int(g.height*300/g.width)),3); A.paste(Image.new('RGB',g.size,LIME),((W-300)//2,330),g.getchannel('A'))
    B=A.copy(); d=ImageDraw.Draw(B); y=800
    for t,z,c in CARD: put(d,t,z,y,z,c); y+=z+30
    a,b=[np.asarray(x)[...,::-1].astype(f32) for x in (A,B)]; return [(a+(b-a)*min(1,(1-(1-min(1,j/9))**3))).astype(np.uint8) for j in range(NC)]
REF=38
if __name__=='__main__':
    c=cv2.VideoCapture('clips/e1.mp4'); REF=liq([c.read()[1] for _ in range(60)][-1])*1.12
    N=sum(s[2] for s in SEG)+NC; D=N/FPS; T0=np.cumsum([0]+[s[2] for s in SEG])/FPS
    A=(f'[1:a]atrim=6.07:{6.07+D},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={D-.5}:d=0.5,volume=-3dB[m];[2:a]aresample=48000,adelay={int(T0[7]*1000+450)}:all=1,volume=-8dB[p];[3:a]aresample=48000,atrim=0:2.9,afade=t=out:st=2.6:d=0.3,adelay={int(T0[8]*1000)}:all=1,volume=-8dB[s];'
       f'[m][p][s]amix=inputs=3:normalize=0:duration=first,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','../one-scoop/music-options-usa/usa1-indie-disco.mp3','-i','../green-break/sfx/cut3/powder.wav','-i','../green-break/sfx/cut3/stir.wav','-filter_complex','[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=2:allf=t[v];'+A,'-map','[v]','-map','[a]','-c:v','libx264','-crf','19.5','-maxrate','4.6M','-bufsize','7M','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(2) as ex:
        for s,P in zip(SEG,ex.map(pic,SEG)):
            if s[3] is not None: a=np.asarray(cap(s[3])).astype(f32); al=a[...,3:]/255; rgb=a[...,2::-1]*al
            for i in P: e.stdin.write((i if s[3] is None else (i*(1-al)+rgb+.5).astype(np.uint8)).tobytes())
    for i in card(): e.stdin.write(i.tobytes())
    e.stdin.close(); assert e.wait()==0; print('frames',N,'s',D,'cuts',T0)
