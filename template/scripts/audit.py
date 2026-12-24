"""Bounded-memory delivery checks for a rendered video including audio and visual cut markers."""
from pathlib import Path
import json,sys,cv2,numpy as np,subprocess
p=Path(sys.argv[1]);video=Path(sys.argv[2]);fin=json.loads((p/'final.json').read_text())
shots=fin['shots']['shots'];lengths=[s['frames'] for s in shots];starts=np.cumsum([0]+lengths[:-1]);mids=set(starts+np.array(lengths)//2)
capture=cv2.VideoCapture(str(video));fps=capture.get(cv2.CAP_PROP_FPS)
assert fps==30
n=0;prev=None;diff=[];tiles=[];black=[];switch=[];lastmask=None
while True:
 ok,f=capture.read()
 if not ok:break
 h,w=f.shape[:2]
 if n in mids:tiles.append(cv2.resize(f,(144,256),interpolation=cv2.INTER_AREA))
 small=cv2.resize(f,(90,160),interpolation=cv2.INTER_AREA)
 if small.mean()<4:black.append(n)
 mask=(f[int(.64*h):int(.733*h),int(.08*w):int(.92*w)].min(axis=2)>229)
 if prev is not None:
  diff.append(float(cv2.absdiff(small,prev).mean()))
  if (mask^lastmask).sum()>.19*max(mask.sum(),lastmask.sum(),1):switch.append(n)
 prev=small;lastmask=mask;n+=1
assert n==sum(lengths) and not black and (w,h)==(fin['shots']['width'],fin['shots']['height']),(n,black,w,h)
audio=subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-map','0:a:0','-ar','16000','-ac','1','-f','f32le','-'])
a=np.frombuffer(audio,dtype='<f4');duration=len(a)/16000
rms=np.sqrt((a[:len(a)//1600*1600].reshape(-1,1600)**2).mean(axis=1))
assert abs(duration-n/fps)<.12 and (rms>.005).mean()>.35,(duration,n/fps)
cut_hits=sum(1 for i in starts[1:] if max(diff[i-1:i+2])>9)
switches=[c['f'] for c in fin['captions'][1:]]
result=dict(width=w,height=h,frames=n,fps=fps,seconds=round(n/fps,3),audio_seconds=round(duration,3),audio_active_percent=round(100*float((rms>.005).mean()),1),shots=len(shots),cuts_with_visual_change=cut_hits,words=len(fin['captions']),caption_changes_at_cue=sum(k in switch for k in switches),black_frames=len(black))
while len(tiles)%8:tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(str(p/'frames.jpg'),np.vstack([np.hstack(tiles[i:i+8]) for i in range(0,len(tiles),8)]))
print(json.dumps(result,indent=2));(p/'audit.json').write_text(json.dumps(result,indent=2))
