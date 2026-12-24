import sys
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2)
for f in sys.argv[1:]:
    import subprocess,numpy as np; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,language='he',word_timestamps=True,beam_size=5)
    print('==',f)
    for g in s: print(' '.join('%s[%.2f-%.2f]'%(w.word.strip(),w.start,w.end) for w in g.words))
