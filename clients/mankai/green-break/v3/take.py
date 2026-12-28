# take.py : joins the segments (shared key frames) into ONE continuous 30 fps take, 6-frame blends on near-identical frames
import cv2,subprocess,numpy as np
W,H=1080,1920; X=6; Z=1.04                                    # crops 74 px off the top (keeps faces out)
def rd(f):
    c=cv2.VideoCapture(f'v3/clips/{f}.mp4'); o=[]
    while 1:
        ok,i=c.read()
        if not ok:break
        o.append(i)
    return o
# Kling clips are 24 fps: every frame is kept and played at 30 (x1.25), no interpolation. PRk was shot as "phone lowers" and is reversed.
S=[rd('AB2'),rd('BGw'),rd('GDw'),rd('DKw'),rd('KKw'),rd('PRk')[::-1][32:],rd('PS2')]
N=900; tot=sum(map(len,S))-X*(len(S)-1); S[-1]=S[-1][:len(S[-1])-(tot-N)]; st=0; T=[]
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','9','-preset','fast','-pix_fmt','yuv420p','-g','15','v3/clips/take.mp4'],stdin=subprocess.PIPE)
M=np.float32([[1/Z,0,(W-W/Z)/2],[0,1/Z,H-H/Z]]); n=0; tail=[]
for k,s in enumerate(S):
    T.append(round(n/30,2)); last=k==len(S)-1; body=s if last else s[:-X]
    for i,f in enumerate(body):
        if i<len(tail): a=(i+1)/(X+1); f=cv2.addWeighted(tail[i],1-a,f,a,0)
        e.stdin.write(cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP).tobytes()); n+=1
    tail=s[-X:]
e.stdin.close();e.wait(); print('starts',T,'frames',n)
d=[np.mean(f[900:1300,480:800]) for f in S[-1]]; b=int(np.argmin(d)); print('blink at',round(T[-1]+b/30,2))
