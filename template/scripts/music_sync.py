"""Position an existing recording within the audible narration. No edge fades."""
import numpy as np
import subprocess
SR=48000

def span(x,relative_db):
    block=SR//200
    frames=x[:len(x)//block*block].reshape(len(x)//block,-1)
    level=np.sqrt(np.mean(frames**2,axis=1))
    if not len(level) or level.max()<1.e-6: raise ValueError("Silent audio")
    threshold=max(np.percentile(level,95),level.max()*.1)*10**(relative_db/20)
    ix=np.flatnonzero(level>=threshold)
    return int(ix[0]*block),int((ix[-1]+1)*block)

def score_for_voice(voice,source):
    start,stop=span(voice,-36)
    first,last=span(source,-9)
    n=stop-start
    music=source[first:last].copy()
    if len(music)<n and len(music)>.95*n:
        # Retain pitch while fitting the recorded phrase to the narration.
        tempo=len(music)/(n+int(.09*SR))
        data=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac',str(music.shape[1]),'-i','pipe:0','-af',f'atempo={tempo}','-f','f32le','-'],input=music.astype('<f4').tobytes())
        music=np.frombuffer(data,dtype='<f4').reshape(-1,music.shape[1])
    if len(music)<n:
        # Overlap only internal loop joins. No ramp at either program boundary.
        overlap=min(SR,len(music)//5)
        src=music
        music=np.empty((n,src.shape[1]),dtype=np.float32)
        i=len(src);music[:i]=src
        blend=np.linspace(0,1,overlap,dtype=np.float32)[:,None]
        while i<n:
            music[i-overlap:i]=music[i-overlap:i]*(1-blend)+src[:overlap]*blend
            count=min(n-i,len(src)-overlap)
            music[i:i+count]=src[overlap:overlap+count]
            i+=count
    music=music[:n]
    # Hard cuts close to zero amplitude within 2 ms, to prevent clicks.
    radius=min(96,n//4)
    a=int(np.argmin(np.max(np.abs(music[:radius]),axis=1)))
    b=n-radius+int(np.argmin(np.max(np.abs(music[-radius:]),axis=1)))+1
    bed=np.zeros((len(voice),music.shape[1]),dtype=np.float32)
    bed[start+a:start+b]=music[a:b]
    print('Narration %.4f–%.4f s, score %.4f–%.4f s, no fade'%tuple(i/SR for i in (start,stop,start+a,start+b)))
    return bed
