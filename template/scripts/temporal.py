"""Find recurring, localized one-frame luminance reversals inside a shot.

Exclude captions and cut boundaries. Repeated peaks in one small area merit
inspection for coplanar surfaces. Facial animation can also trigger the test.
"""
from pathlib import Path
import json,sys
import cv2 as cv
import numpy as np

def scan(project,video):
    shots=json.loads((project/'final.json').read_text())['shots']['shots']
    stream=cv.VideoCapture(str(video))
    report=[]
    n=0
    for shot in shots:
        peaks=[]
        prev=mid=None
        for j in range(shot['frames']):
            ok,frame=stream.read()
            if not ok:raise ValueError(f'Frame {n} missing')
            gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
            H,W=gray.shape
            gray[round(H*.636):round(H*.755)]=0
            if j>=2:
                flip=cv.min(cv.absdiff(prev,mid),cv.absdiff(mid,gray))
                flip[cv.absdiff(prev,gray)>16]=0
                grid=cv.resize(flip,(27,48),interpolation=cv.INTER_AREA)
                peaks.append(grid)
            prev,mid=mid,gray
            n+=1
        if not peaks:continue
        cubes=np.stack(peaks)
        count=(cubes>=35).sum(axis=0)
        samples=np.unravel_index(cubes.argmax(),cubes.shape)
        f,y,x=map(int,samples)
        repeats=int(count.max())
        report.append(dict(shot=shot['id'],start=n-shot['frames'],peak=int(cubes.max()),
          peak_frame=n-shot['frames']+f+1,xy=[round((x+.5)*W/27),round((y+.5)*H/48)],
          repeated_flips=repeats,review=repeats>=3,
          shake=bool(shot['camera'].get('shake'))))
    stream.release()
    return report

if __name__=='__main__':
    rows=scan(Path(sys.argv[1]),sys.argv[2])
    Path(sys.argv[3]).write_text(json.dumps(rows,indent=1))
    print('Review candidates:',[r['shot'] for r in rows if r['review']])
    print('Camera shake:',[r['shot'] for r in rows if r['shake']])
