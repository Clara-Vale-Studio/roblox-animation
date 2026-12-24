"""Lay a finished instrumental recording under the existing film. Never change video frames."""
import argparse,subprocess
from music_sync import score_for_voice
import numpy as np
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('film',type=Path);p.add_argument('score',type=Path);p.add_argument('output',type=Path)
p.add_argument('--under',type=float,default=8)
p.add_argument('--voice',type=Path,required=True)
args=p.parse_args()
assert args.film.resolve()!=args.output.resolve()
sr=48000
duration=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','default=noprint_wrappers=1:nokey=1',str(args.film)]))
n=round(duration*sr)
def read(file):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-f','f32le','-ar',str(sr),'-ac','2','-'])
 data=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
 return data
def rms(a):return float(np.sqrt(np.mean(a*a)+1e-12))
def fit(a):return np.pad(a[:n],((0,max(n-len(a),0)),(0,0)))
main=fit(read(args.film))
bed=score_for_voice(fit(read(args.voice)),read(args.score))
bed*=rms(main)/rms(bed)*10**(-args.under/20)
mix=main+bed
mix*=min(1,.87/np.max(np.abs(mix)))
print('duration',duration,'seconds, score relative to program',round(20*np.log10(rms(bed)/rms(main)),1),'dB')
subprocess.run(['ffmpeg','-v','error','-y','-i',str(args.film),'-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(args.output)],input=mix.astype('<f4').tobytes(),check=True)
