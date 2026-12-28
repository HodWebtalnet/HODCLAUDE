# Mankai "green pause": five almost static slides, one glass in one place, straight cuts every 2 s (music chord changes), last slide 3 s.
# usage: python3 -I edit.py <fonts_dir> <logo.png> <out.mp4> [--sheet sheet.jpg]
import cv2,sys,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter1d as gf
from PIL import Image,ImageDraw,ImageFont
FD,LOGO,OUT=sys.argv[1:4]; W,H,FPS=1080,1920,30; GREEN,LIME,WHITE=(0,67,18),(193,249,110),(255,255,255); f32=np.float32
SEG=[(1,45,60),(2,55,60),(3,50,60),(4,40,60),(5,15,90)]           # clip, first frame, frames
AT=(8,-20); Z=1.034                                               # common glass position (offset from the stills), cover zoom
CAPS=[(250,[("הפסקה ירוקה","M",124),("באמצע היום.","M",124)]),(262,[("בין פגישה לפגישה.","M",116)]),(262,[("רגע לפני שהילדים חוזרים.","M",92)]),
      (262,[("כשהבצק תופח.","M",124)]),(204,[("כוס מים, כפית מנקאי,","M",84),("וכמה רגעים שהם רק שלכם.","M",76,"mark")])]
def pic(s):
    k,a,n=s; c=cv2.VideoCapture(f'clips/c{k}.mp4'); F=[]
    for _ in range(a+n):F.append(c.read()[1])
    g=[cv2.cvtColor(i,6) for i in F]; m=np.zeros_like(g[0]); m[840:1220,230:560]=255
    p=x0=cv2.goodFeaturesToTrack(g[0],150,.01,8,mask=m); T=[(0,0)]
    for u,v in zip(g,g[1:]): p=cv2.calcOpticalFlowPyrLK(u,v,p,None,winSize=(31,31))[0]; T.append(np.median((p-x0)[:,0],0))
    T=np.array(T)[a:]; S=gf(T,4,axis=0,mode='nearest'); mu=S.mean(0)
    yy,xx=np.mgrid[0:H,0:W].astype(f32); w=np.exp(-(np.clip(np.hypot((xx-440)/330,(yy-960)/330)-.75,0,None)/.35)**2).astype(f32)   # 1 on hand+glass, fades to 0 on the room
    bx=(xx-W/2)/Z+W/2-(AT[0]-mu[0]); by=(yy-H/2)/Z+H/2-(AT[1]-mu[1]); bx,by=f32(bx),f32(by); wb=cv2.remap(w,bx,by,1)
    assert bx.min()>=-.5 and by.min()>=-.5 and bx.max()<=W+.5 and by.max()<=H+.5,(k,bx.min(),by.min(),bx.max(),by.max())
    print(k,'mean',mu.round(1),'jitter px',np.abs(T-S).max(0).round(1),flush=True)
    return [cv2.remap(F[a+j],bx-wb*f32(S[j][0]-T[j][0]),by-wb*f32(S[j][1]-T[j][1]),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for j in range(n)]
def type_(i):
    L=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(L); y,ls=CAPS[i]
    for t,_,z,*fl in ls:
        f=ImageFont.truetype(f'{FD}/Manhattan-650.ttf',z); b=d.textbbox((0,0),t,font=f,direction='rtl',language='he',anchor='ls'); h=int(z*1.05+30); w=b[2]-b[0]+72; assert w<960,(t,w)
        d.rounded_rectangle([(W-w)/2,y,(W+w)/2,y+h],h//2,fill=(0,67,18,240) if fl else (255,255,255,240))
        d.text((W/2-(b[0]+b[2])/2,y+h/2-(b[1]+b[3])/2),t,font=f,fill=LIME if fl else GREEN,direction='rtl',language='he',anchor='ls'); y+=h+14
    if i==4:
        g=Image.open(LOGO).convert('RGBA'); g=g.crop(g.getbbox()); g=g.resize((210,int(g.height*210/g.width)),3); L.alpha_composite(Image.merge('RGBA',(*[Image.new('L',g.size,v) for v in GREEN],g.getchannel('A'))),((W-210)//2,132))
    print(i+1,'text bottom',y-14); return L
P=list(ThreadPoolExecutor(3).map(pic,SEG)); TL=[type_(i) for i in range(5)]; N=sum(len(p) for p in P); D=N/FPS
V='noise=c0s=3:c1s=1:c2s=1:allf=t,format=yuv420p'
A=(f'[1:a]atrim=0.05:{D+.05},asetpts=PTS-STARTPTS,afade=t=out:st={D-.5}:d=0.5[m];[2:a]aresample=48000,adelay=8000|8000,volume=-9dB[s];[m][s]amix=inputs=2:normalize=0:duration=longest,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i','sfx/music.mp3','-i','../green-break/sfx/cut3/stir.wav','-filter_complex',f'[0:v]{V}[v];{A}','-map','[v]','-map','[a]','-c:v','libx264','-crf','19','-maxrate','7M','-bufsize','9M','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for p,t in zip(P,TL):
    a=np.asarray(t).astype(f32); al=a[...,3:]/255; rgb=a[...,2::-1]*al; y0,y1=np.where(al.max((1,2))>0)[0][[0,-1]]; y1+=1
    for i in p:
        i=i.copy(); i[y0:y1]=(i[y0:y1]*(1-al[y0:y1])+rgb[y0:y1]+.5).astype(np.uint8); e.stdin.write(i.tobytes())
e.stdin.close(); assert e.wait()==0; print('frames',N,'s',D)
