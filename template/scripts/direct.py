"""Turn one line per beat and optional shot directions into word-indexed Remotion props."""
import json,sys,re
from pathlib import Path
d=Path(sys.argv[1]);load=lambda n:json.loads((d/n).read_text())
def save(n,data):(d/n).write_text(json.dumps(data,indent=1))
words=load('words.json')['words']
lines=[l.strip() for l in (d/'script.txt').read_text().splitlines() if l.strip()]
cfg=load('direction.json') if (d/'direction.json').is_file() else {}
def costume(hair,hue,body,pants):
 return dict(skin='#ffdbb4',hair=dict(style=hair,color=hue),outfit=dict(torso=dict(kind='coat',color=body,trim='#ffc450'),sleeves=dict(color=body,length=.81),legs=dict(color=pants,shoes='#291a25')))
cast={'june':costume('bob','#70341c','#bf1936','#25304a'),'granny':costume('curly','#c7aaa1','#773679','#42304a'),'driver':costume('beanie','#18223a','#125057','#192432'),'driver2':costume('sidePart','#452d21','#125057','#192432')}
cast.update(lucy=cast['june'],gran=cast['granny'])
if (d/'cast.json').exists():cast.update(load('cast.json'))
save('cast.json',cast)
if (d/'plan.txt').exists():plan=[l.strip() for l in (d/'plan.txt').read_text().splitlines() if l.strip()]
else:
 plan=[]
 for i,l in enumerate(lines):
  s=l.lower();who='granny' if 'grandma' in s else 'driver' if 'driver' in s else 'june'
  place='home' if any(x in s for x in ['room','home','door','kitchen','grandma','house']) else 'bus' if 'bus' in s else 'stop'
  face='worried' if '?' in s or 'never' in s else 'happyArcs' if 'smil' in s else ['dotSmile','blank','stunned','worried'][i%4]
  act='wave' if 'wave' in s else ['look','pointUp','deny','nod','shrugOut'][i%5]
  if 'cry' in s or 'tears' in s:face,act='tear','sob'
  if 'scream' in s:face,act='scream','armsUp'
  if 'never wave' in s:act='deny'
  if 'laugh' in s:face='laugh'
  if 'two grandmas' in s:plan.append('twins');continue
  if 'clock' in s:plan.append('clock');continue
  if 'ran ' in s or 'running' in s:plan.append('run');continue
  parts=[f'{place} {who} {face} {act} {8+i%4}']
  for j in range(6,len(l.split())-2,6):
   parts.append(f'{j} {place} {who} {face} look {7 if j%12 else 12}')
  plan.append(' | '.join(parts))
 (d/'plan.txt').write_text('\n'.join(plan)+'\n')
assert len(plan)==len(lines),(len(plan),len(lines))
events=[];num=0
for n,(l,row) in enumerate(zip(lines,plan)):
 for j,part in enumerate(row.split('|')):
  args=part.split();offset=int(args.pop(0)) if j else 0
  assert offset<len(l.split()),(l,offset)
  events.append((num+offset,n,args))
 num+=len(l.split())
assert num==len(words)
def actor(name,x=0,z=0,yaw=0,face='blank',clip='rest',size=1,**kw):
 return dict(character=name,pos=[x,z],yaw=yaw,faces=[dict(f=0,v=face)],clips=[dict(at=0,clip=clip)],size=size,**kw)
shots=[]
for idx,(cue,n,a) in enumerate(events):
 k=a[0];nextcue=events[idx+1][0] if idx+1<len(events) else num
 sec=(words[nextcue]['t'] if nextcue<num else words[-1]['end']+1)-words[cue]['t']
 line=lines[n];side=1 if idx%2 else -1
 room=k in ['home','twins','window','coat','clock'] or k=='girls' and n in cfg.get('indoorGirls',[])
 bus=k in ['bus','buswide','drive','arrival','glass','full','fullwide','pair','hug']
 night=not room and n not in cfg.get('day',[i for i,l in enumerate(lines) if not re.search('night|dark|moon|midnight|evening',l,re.I)])
 params=dict(room=room,bus=bus,night=night,noCoat=n>cfg.get('removeCoatAfter',len(lines)));x,y,z,dist,angle,up=0,3.9,0,10,side*.14,.7
 people=[];push=.82;insert=None
 if k in ['home','window','bus','stop','glass','fireStreet','waterStreet','fireCourtyard','waterCourtyard','kitchen','nightField']:
  _,who,face,act,ds,*prop=a;dist=float(ds);x=-3.1 if k=='window' else (-2.55 if room and idx%3==0 else 2.66 if room and idx%3==1 else 0)
  if k=='glass':params['window']=True;z=-1.85;y=4.97;up=.34
  else:y=4.42 if dist<8 else 3.98 if dist<11 else 3.57
  yaw=side*21
  if prop:yaw=side*9;angle=.02;x-=.4
  av=actor(who,x+(.4 if prop else 0),z,yaw,face,act)
  if k=='glass':av.update(elevation=.52,contactShadow=0)
  if prop:av['prop']=prop[0]
  if k=='glass':av['yaw']=4*side;av['pos'][1]=-1.85
  if prop==['hat'] and act=='hold':av['clips'][0]['clip']='offer'
  if who=='june' or '"' in line:av['talk']=True
  if act in ['wave','pointUp','offer'] and sec>1.2:av['clips'][0]['at']=min(8,int(sec*5))
  if sec>1.35 and face not in ['tear','laugh','scream','hollowShock','angryFrown']:
   av['faces'].append(dict(f=round(sec*16),v={'worried':'nervous','blank':'stunned','smug':'dotSmile','dotSmile':'bigHappy','angryTalk':'angryFrown','stunned':'worried'}.get(face,face)))
  people=[av]
  if idx==0 and cfg.get('openingBus'):params.update(bus=True);angle=.28;up=2.2;push=.68
 elif k in ['twins','girls','pair']:
  pair=['granny','gran'] if k=='twins' else ['june','lucy'] if k=='girls' else ['granny','june']
  face=a[1] if len(a)>1 else 'dotSmile';dist=18.7;push=.9;angle=.055*side;y=3.14;up=1.7
  for j,who in enumerate(pair):
   act='armsUp' if face=='scream' else 'nod' if face=='happyArcs' else 'look' if j else 'rest'
   people.append(actor(who,(-1 if not j else 1)*(1.96 if k=='pair' else 2.26),0,(1 if not j else -1)*(6 if k=='pair' else 23),face,act,talk=face=='happyArcs'))
 elif k=='hug':
  people=[actor('granny',-.88,0,64,'happyArcs','hug'),actor('lucy',.96,.38,-112,'tear','hug',.84)];dist=12;y=3.43;angle=.42
 elif k in ['run','arrival']:
  people=[actor('lucy' if k=='arrival' else 'june',-1,-2.2,14,'worried','runLeaning',to=[1,4.3])]
  dist=13;y=3.45;up=2;push=.98
 elif k=='sign':params['rule']=True;z=-1;y=4.56;dist=11.5;angle=.04
 elif k=='coat':x=5.45;y=3.79;z=-3.7;dist=9.7;angle=-.18
 elif k=='clock':x=1;y=6;z=-4;dist=7.6;up=.06;angle=-.05
 elif k in ['photo','ticket','cross']:
  params['room']=room or n in cfg.get('indoorInsert',[]);params['insert']=k;y=4.5;z=1;angle=.02;dist=11.45;push=.89
 elif k in ['drive','buswide','fullwide','full','stopwide']:
  if k.startswith('full'):params.update(riders=cast['driver'])
  if k=='drive':params['drive']=True
  if k=='stopwide':params['rule']=True
  dist=15 if k=='full' else 31 if k=='fullwide' else 29
  z=-3;y=5 if k=='full' else 4;angle=.08 if k=='full' else -.39;up=1 if k=='full' else 4
  if k=='fullwide':push=.61
  if k=='full':push=.67;angle=.12;up=.15
 else:raise ValueError(a)
 def key(u,r,ang,h,offset=0):
  dx=(2*u-1) if k in ['run','arrival'] else 0;dz=6.5*u-2.2 if k in ['run','arrival'] else 0
  return dict(u=u,pos=[x+dx+r*ang,y+h,z+dz+r],target=[x+dx+offset,y,z+dz])
 whip=idx>0 and (n in cfg.get('whip',list(range(3,len(lines),5))) and events[idx-1][1]!=n or k in ['sign','cross'])
 keys=[key(0,dist,angle,up,side*dist*.135 if whip else 0)]
 if whip:keys.append(key(min(.32,.22/sec),dist*.975,angle,up) | {"ease":"easeOutSine"})
 keys.append(key(1,dist*push,angle-side*.081,up*.57))
 cam=dict(keys=keys,fov=47,roll=side*(1.8 if whip else 1.15 if idx%4==0 else 0))
 if n in cfg.get('shake',[]):cam['shake']=[dict(f0=0,f1=9,ampDeg=[.08,.05],mode='random',decay=.75)]
 light=dict(hemi=dict(sky='#c4d1ff' if night else '#fff2e6',ground='#886e84' if night else '#ba9695',intensity=0.93 if night else 1.58),key=dict(color='#ffcd9a' if night else '#ffe7c8',from_=[-.72,.48,.88],intensity=1.94 if night else 1.94,shadow=True))
 light['key']['from']=light['key'].pop('from_')
 fx=[]
 if whip:fx.append(dict(type='whoosh_quick',at=0,gain=-5,lead=.07))
 if k in ['photo','ticket','cross','clock','sign','coat']:fx.append(dict(type={'clock':'clock_tick','photo':'camera_shutter','cross':'click'}.get(k,'pop_soft'),at=0,gain=-5))
 if k=='run':fx.append(dict(type='whoosh_air',at=3,gain=-8))
 if k=='glass' and n in cfg.get('knock',[]):fx.append(dict(type='click',at=6,gain=-4))
 if k=='drive':fx.append(dict(type='transition',at=2,gain=-5))
 if n in cfg.get('bell',[])+cfg.get('burst',[]) and (idx==0 or events[idx-1][1]!=n):fx.append(dict(type='riser_burst' if n in cfg.get('burst',[]) else 'bell_pop',at=0,gain=-6,lead=.19))
 if n in cfg.get('riser',[]) and not(idx and events[idx-1][1]==n):fx.append(dict(type='riser_fear',at=0,gain=-10))
 shots.append(dict(id=f'{idx:03}_{k}',cue=cue,set=k if k in ['fireStreet','waterStreet','fireCourtyard','waterCourtyard','kitchen','nightField'] else 'borough',look='NIGHT_EMBER' if night else 'DAY_COOL',lookOverrides=dict(lights=light),setParams={'table':None,'chairs':[]} if k=='kitchen' else params,actors=people,camera=cam,sfx=fx,motionBlur=[ [0,7] ] if whip else 'off'))
save('story.json',dict(width=540,height=960,names=cfg.get('names',[]),endHoldFrames=25,shots=shots))
