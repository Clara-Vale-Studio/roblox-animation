import json,sys,re,wave
import numpy as np
from pathlib import Path
p=Path(sys.argv[1]);a=p/'audio'
w=json.loads((a/'edge.json').read_text())['words']
raw=(p/'script.txt').read_text().split()
norm=lambda x:''.join(c for c in x.casefold() if c.isalnum())
if [norm(x) for x in raw]!=[norm(x['w']) for x in w]:
 raise SystemExit('Token mismatch. Use scripts/align.py on narration.wav before building shots.')
with wave.open(str(a/'narration.wav')) as f:
 sr=f.getframerate();x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
hop=sr//100
quiet=np.max(np.abs(x[:len(x)//hop*hop].reshape(-1,hop).astype(float)),axis=1)<105
keep=np.ones(len(x),bool);delta=0
for i,q in enumerate(w):
 if i:
  lo=int(prev*100);hi=int(q['t']*100);gap=hi-lo
  if gap>36:
   edges=np.diff(np.r_[0,quiet[lo:hi],0].astype(int))
   b,c=max(zip(np.where(edges==1)[0],np.where(edges==-1)[0]),key=lambda v:v[1]-v[0],default=(0,0))
   n=min(c-b-10,gap-(48 if i>=len(w)-2 else 25 if i<40 else 34))
   if n>0:
    j=lo+(b+c-n)//2
    keep[j*hop:(j+n)*hop]=False;delta+=n
 prev=q['end'];q.update(w=raw[i],t=round(q['t']-delta/100,3),end=round(prev-delta/100,3))
end=min(keep.sum()/sr,w[-1]['end']+.21)
with wave.open(str(a/'voice.wav'),'wb') as f:f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes(x[keep][:int(end*sr)].tobytes())
(p/'words.json').write_text(json.dumps(dict(words=w,speech_end=end),indent=1))
print(len(w),end,round(len(w)*60/end,1),'wpm')
