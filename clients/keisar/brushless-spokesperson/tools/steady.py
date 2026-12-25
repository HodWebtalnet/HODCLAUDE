# steady.py video orig.wav : does the lip/voice offset stay constant over time? + original-voice check
import sys,runpy,subprocess,numpy as np
v,o=sys.argv[1:3]; sys.argv=['s',v,o,'0','30']; sys.path.insert(0,'/tmp/claude-0/s/864491050138/scratchpad/tools'); G=runpy.run_path('/tmp/claude-0/s/864491050138/scratchpad/tools/snet.py'); V,A=G['V'].numpy(),G['A'].numpy(); k=min(len(V),len(A)); vs=10
D=np.full((k,2*vs+1),np.nan)
for i in range(k):
    for s in range(-vs,vs+1):
        if 0<=i+s<k: D[i,s+vs]=np.linalg.norm(V[i]-A[i+s])
r=[]
for c in range(0,k-49,25): m=np.nanmean(D[c:c+50],0); r.append('%+d(%.1f)'%(vs-m.argmin()-0,np.median(m)-m.min()))
print('STEADY',v,'offset(conf) per 2s window:',' '.join(r))
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(float)
x,y=rd(v),rd(o); out=[]
for t in (1,3,6):
    g=y[t*8000:(t+1)*8000]; w=x[max(0,t*8000-2400):t*8000+10400]; c=np.correlate(w,g,'valid'); e=np.sqrt(np.convolve(w**2,np.ones(8000),'valid')); q=np.abs(c)/(e*np.linalg.norm(g)+1e-6); out.append('%.2f@%+dms'%(q.max(),(q.argmax()-(t*8000-max(0,t*8000-2400)))/8))
print('VOICE',v,out)
