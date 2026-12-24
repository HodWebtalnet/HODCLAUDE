# skin.py synced.mp4 source.mp4 out.mp4 : restore fine skin texture of source around (not on) the lips; keeps audio
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
a,b,out=sys.argv[1:4]; R='/tmp/claude-0/s/864491050138/scratchpad/'
det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=R+'mp/fl.task'),running_mode=vision.RunningMode.IMAGE,num_faces=1))
LIP=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
ca,cb=cv2.VideoCapture(a),cv2.VideoCapture(b); w,h=int(ca.get(3)),int(ca.get(4)); fps=ca.get(5)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],stdin=subprocess.PIPE)
rng=np.random.default_rng(1); n=0
def lips(f):
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f[...,::-1])))
    return np.array([(q.x*w,q.y*h) for q in r.face_landmarks[0]]) if r.face_landmarks else None
while True:
    k,x=ca.read(); k2,y=cb.read()
    if not(k and k2): break
    x=x.astype(np.float32); yf=y.astype(np.float32); ch=cv2.GaussianBlur(np.abs(x-yf).max(2),(0,0),6); m=np.clip((ch-1.5)/3,0,1)
    e=np.zeros((h,w),np.float32)
    for f in (x.clip(0,255).astype(np.uint8),y):
        L=lips(f)
        if L is not None: cv2.fillConvexPoly(e,cv2.convexHull(L[LIP].astype(np.float32)).astype(np.int32),1)
    e=cv2.GaussianBlur(cv2.dilate(e,np.ones((9,9))),(0,0),4); hp=lambda v:v-cv2.GaussianBlur(v,(0,0),2.2)
    g=(m*(1-e))[...,None]; lp=(m*e)[...,None]
    x=x+g*(hp(yf)-hp(x))+lp*(0.5*hp(x)+rng.normal(0,1.2,(h,w,1)).astype(np.float32))
    p.stdin.write(x.clip(0,255).astype(np.uint8).tobytes()); n+=1
p.stdin.close(); p.wait(); print('frames',n)
