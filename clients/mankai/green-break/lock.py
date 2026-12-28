# lock.py : measure glass drift (px at 1080 wide) in clips vs their first frame (ECC on the glass rim area)
import cv2,sys,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f); fr=[]
    while True:
        ok,i=c.read()
        if not ok: break
        fr.append(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY))
    h,w=fr[0].shape; y0,y1,x0,x1=int(.395*h),int(.50*h),int(.33*w),int(.68*w)
    T=fr[0][y0:y1,x0:x1].astype(np.float32); D=[]
    for g in fr[::4]:
        M=np.eye(2,3,dtype=np.float32)
        try: _,M=cv2.findTransformECC(T,g[y0:y1,x0:x1].astype(np.float32),M,cv2.MOTION_TRANSLATION,(3,60,1e-4),None,5); D.append((M[0,2],M[1,2]))
        except Exception: D.append((9,9))
    D=np.array(D); print(f,w,h,len(fr),'fps',c.get(5),'max dx %.1f dy %.1f'%(abs(D[:,0]).max(),abs(D[:,1]).max()))
