"""Run from a studio with .venv/bin/python scripts/produce.py SLUG --edge [--script path]."""
import argparse,subprocess,json,re,sys,os,hashlib,shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
ap=argparse.ArgumentParser()
ap.add_argument('slug',type=str)
ap.add_argument('--script',type=Path)
source=ap.add_mutually_exclusive_group(required=True)
source.add_argument('--edge',action='store_true',help='Send the script text to Microsoft Edge TTS')
source.add_argument('--audio',type=Path,help='Use an existing spoken recording, aligned locally')
source.add_argument('--reuse',action='store_true',help='Use already timed voice.wav and words.json')
ap.add_argument('--voice',help='Edge voice for this script')
ap.add_argument('--prepare-only',action='store_true')
ap.add_argument('--custom-shots',action='store_true',help='Use the existing story.json verbatim')
ap.add_argument('--overwrite',action='store_true')
ap.add_argument('--no-music',action='store_true',help='Keep only voice and effects')
ap.add_argument('--remix',action='store_true',help='Reuse the existing picture after audio-only edits')
args=ap.parse_args()
if args.voice:
 if not args.edge:ap.error('--voice requires --edge')
 os.environ['EDGE_VOICE']=args.voice
if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',args.slug):ap.error('Use letters, numbers, hyphens or underscores')
p=Path('projects')/args.slug
video=Path('out')/(args.slug+'.mp4')
if video.exists() and not (args.overwrite or args.prepare_only):ap.error('Existing video. Pick a new slug or pass --overwrite')
a=p/'audio';a.mkdir(parents=True,exist_ok=True);script=p/'script.txt'
if args.script:
 if script.exists() and script.resolve()!=args.script.resolve():ap.error('Project script exists. Use a new slug.')
 if not script.exists():
  lines=[x.strip() for x in args.script.read_text().splitlines() if x.strip()]
  if len(lines)==1:lines=re.split(r'(?<=[.!?])\s+',lines[0])
  script.write_text('\n'.join(lines)+'\n')
content=script.read_text().strip()
if not content:ap.error('Empty script')
def run(*cmd):subprocess.run(list(map(str,cmd)),check=True)
py=sys.executable
def tool(name,*params):run(py,'scripts/'+name+'.py',*params)
def align():
 if not os.getenv('WHISPER_MODEL'):
  models=list(Path.home().glob('.cache/huggingface/hub/models--Systran--faster-whisper-medium/snapshots/*/model.bin'))
  if models:os.environ['WHISPER_MODEL']=str(models[0].parent)
 tool('align',a/'voice.wav',script,p/'words.json')
if args.edge:
 digest=hashlib.sha256(json.dumps([content,os.getenv('EDGE_VOICE','en-US-ChristopherNeural'),os.getenv('EDGE_RATE','+20%')]).encode()).hexdigest()
 cache=a/'voice.sha256'
 if not cache.exists() or cache.read_text()!=digest or not all((a/f).exists() for f in ['edge.json','narration.wav']):
  tool('edge_voice',p)
  cache.write_text(digest)
 try:tool('pace',p)
 except subprocess.CalledProcessError:
  shutil.copyfile(a/'narration.wav',a/'voice.wav')
  align()
elif args.audio:
 if args.audio.resolve()!=(a/'voice.wav').resolve():
  run('ffmpeg','-v','error','-y','-i',args.audio,'-ar','48000','-ac','1',a/'voice.wav')
 align()
words=json.loads((p/'words.json').read_text())['words']
if [w['w'] for w in words]!=content.split():ap.error('Timed words do not match the current script')
tool('voice_check',a/'voice.wav',p/'words.json')
if not args.custom_shots:tool('direct',p)
for task in ['build-video','storyboard']:run('node','--import','tsx','scripts/'+task+'.ts',p)
tool('mix_audio',a/'voice.wav',p/'words.json',a/'mix.wav','--sounds',p/'sounds.json')
if not args.prepare_only:
 run('bash','scripts/export.sh',args.slug,'dry' if args.no_music else 'piano','remix' if args.remix else 'render')
 tool('audit',p,video)
 tool('temporal',p,video,p/'temporal.json')
 print(video.resolve())
