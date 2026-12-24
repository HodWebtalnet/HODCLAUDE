import cv2,numpy as np,sys
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f); p=None; o=[]
    while True:
        k,x=c.read()
        if not k: break
        x=cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(180,320)).astype(float); o+=[] if p is None else [np.abs(x-p).mean()]; p=x
    v=np.array(o); print(f,'mean %.1f max %.1f near-still %d/%d jumpiness %.2f'%(v.mean(),v.max(),(v<.5).sum(),len(v),np.abs(np.diff(v)).mean()/v.mean()))
