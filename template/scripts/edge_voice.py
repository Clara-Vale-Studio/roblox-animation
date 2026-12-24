"""Explicit Edge TTS mode. Only the written script is sent to the service."""
import asyncio,sys,subprocess,json,re,os
from pathlib import Path
import edge_tts
d=Path(sys.argv[1])
voice=os.getenv('EDGE_VOICE','en-US-ChristopherNeural')
rate=os.getenv('EDGE_RATE','+20%')
lines=d.joinpath('script.txt').read_text().strip().splitlines()
p=d/'audio';p.mkdir(exist_ok=True)
async def main():
 raw=' '.join(lines)
 out=bytearray();words=[]
 async for chunk in edge_tts.Communicate(raw,voice,rate=rate,boundary='WordBoundary').stream():
  if chunk['type']=='audio':out.extend(chunk['data'])
  elif chunk['type']=='WordBoundary':
   start=chunk['offset']/1e7
   words.append(dict(w=chunk['text'],t=round(start,3),end=round(start+chunk['duration']/1e7,3)))
 if not out or not words:raise RuntimeError('Missing voice or word timestamps')
 (p/'edge.mp3').write_bytes(out)
 (p/'edge.json').write_text(json.dumps(dict(voice=voice,rate=rate,words=words),indent=1))
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(p/'edge.mp3'),'-ar','48000','-ac','1',str(p/'narration.wav')],check=True)
 print(len(raw.split()),len(words),words[:4],words[-3:])
asyncio.run(main())
