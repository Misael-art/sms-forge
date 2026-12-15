"""Mux one unmodified performance. Synchronize by the pause before contact."""
from pathlib import Path
from hashlib import sha256
import sys,json,subprocess
import numpy as np
from scipy.io.wavfile import read, write
from PIL import Image

q=Path(sys.argv[1])
def get(n):return json.loads((q/(n+'.json')).read_text())
session=get('sessao')
v=get('video')
sr,x=read(q/'monitor.wav')
assert sha256(x.tobytes()).hexdigest()==session['audio']['digest']
assert session['session']==v['session_id'] and session['rom_sha256']==v['rom_sha256']
src=Path(v['raw_rgb24'])
with src.open('rb') as f:
    import hashlib
    assert hashlib.file_digest(f,'sha256').hexdigest()==v['raw_sha256']
hz=v['playback_hz']
pix=np.memmap(src,dtype=np.uint8,mode='r').reshape(-1,192,256,3)
# Framebuffer callback may be one frame behind the published counter.
assert len(pix)>=930
# Probe state and display callback are sampled at different phases.
# Cross-check stepped captures of this ROM against the free-running callback.
matches={}
for marker in sorted(q.glob('f???.png')):
    tick=int(marker.stem[1:])
    info=get(marker.stem)
    assert info['rom_sha256']==session['rom_sha256']
    sample=np.asarray(Image.open(marker).convert('RGB'))
    matches[tick]=[k for k in range(tick-3,tick+1) if np.array_equal(sample,pix[k])]
    assert matches[tick] and info["session_id"]==session["session"],marker
assert all((t-2) in v for t,v in matches.items())
(q/'alinhamento.json').write_text(json.dumps(matches,indent=2))
white=np.all(pix[814:832,40:152,16:240]==255,axis=3).sum((1,2))
hit=int(np.argmax(white))+814
z=x.astype(float)
if z.ndim>1:z=z.mean(axis=1)
peak=np.max(abs(z))
block=80
env=np.std(z[:len(z)//block*block].reshape(-1,block),axis=1)
onset=np.where(env>.04*env.max())[0][0]*block
near=round((onset+820*sr/hz)/block)
# A quiet stretch before the attack is unambiguous in the original cue.
contrast=np.array([env[i:i+10].mean()-env[i-40:i].mean() for i in range(near-90,near+90)])
contact=(near-90+int(contrast.argmax()))*block
start=contact-round(hit*sr/hz)
print('AV',len(pix),hit,onset,contact,start,peak,white[hit-814],flush=True)
assert abs(hit-820)<=3 and abs(start-onset)<.10*sr
end=start+round(sr*930/hz)
assert 0<=start<end<=len(x)
audio=q/'Algol.wav'
write(audio,sr,x[start:end])
target=q/'Guardioes-de-Algol-SMS.mp4'
gain=min(8.,29000/peak)
if 'native' in sys.argv:
    assert sha256((q/'nativo.mp4').read_bytes()).hexdigest()==v['sha256']
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-threads','1',
        '-i',str(q/'nativo.mp4'),'-i',str(audio),'-map','0:v','-map','1:a',
        '-t',str(930/hz),'-c:v','copy','-c:a','copy',str(q/'Algol-PCM.mkv')],check=True)
    sys.exit(0)
if 'report-only' not in sys.argv:
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-threads','1',
        '-f','rawvideo','-pix_fmt','rgb24','-s','256x192','-r',str(hz),'-i',str(src),
        '-i',str(audio),'-filter_threads','1','-vf','trim=end_frame=930,scale=1024:768:flags=neighbor,setsar=1',
        '-vcodec','libx264','-pix_fmt','yuv420p','-threads','1','-preset','veryfast','-crf','12',
        '-af','volume='+str(gain),'-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],check=True)
(q/'av.json').write_text(json.dumps(dict(session=session['session'],rom_sha256=v['rom_sha256'],
    hz=hz,frames=930,visual_peak=hit,attack_sample=contact,first_sound=int(onset),
    audio_start=start,rate=sr,gain=gain,sha256=sha256(target.read_bytes()).hexdigest()),indent=2))
for name,ticks in [('cenas',[24,73,179,278,385,490,588,677,801,820,855,902]),
                   ('impacto',[776,805,820,834,845,853,865,886,905])]:
    sheet=Image.new('RGB',(3*256,len(ticks)//3*192))
    for i,t in enumerate(ticks):
        sheet.paste(Image.fromarray(pix[t]),(i%3*256,i//3*192))
    sheet.save(q/(name+'.png'))

def ref(tick):
    path=q/f'f{tick:03d}.png'
    return dict(path=path.name,sha256=sha256(path.read_bytes()).hexdigest())

def test_box(name,x,y,region,expect):
    return dict(id=name,reference=ref(x),comparisons=[ref(y)],box=region,expect=expect)

marks=dict(schema='sms_cutscene_timing_v1',total_frames=930,
    events=[dict(id='pausa',frame=811),dict(id='clarão',frame=hit),dict(id='ataque',frame=round((contact-start)*hz/sr))],
    relations=[{'from':'pausa','to':'clarão','gap':[9,9]},{'from':'clarão','to':'ataque','gap':[0,0]}],
    regions=[test_box('olhar',25,70,[52,83,104,116],'changes'),
             test_box('diadema',25,70,[135,40,171,72],'equal'),
             test_box('cabelo',578,590,[201,77,238,95],'changes'),
             test_box('rosto',578,590,[100,65,133,87],'equal')])
(q/'marcas.json').write_text(json.dumps(marks,indent=2,ensure_ascii=False))
