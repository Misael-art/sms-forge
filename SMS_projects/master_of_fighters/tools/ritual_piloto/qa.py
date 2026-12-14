"""Prove one complete performance, live replay, input, audio and teardown."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import time
import shutil
import sys
import subprocess
from tempo import TOTAL, CALL, CRY, LENGTH
from capture_audio import record_private_pcm, write_wav, _peak
from session_bridge import isolated
from measure_worst_frame import profile_vcounter_candidates

project=Path(__file__).resolve().parents[2]
root=project.parents[1]
isolated.DEFAULT_ROOT=root/'.runtime/qa'
rev=sys.argv[1]
candidate=project/f'out/candidates/ritual_piloto_{rev}/rom/master_of_fighters.sms'
out=project/'out/qa/ritual_piloto'/sys.argv[2]
out.mkdir(exist_ok=False,parents=True)
digest=isolated.sha(candidate)
result=dict(rom_sha256=digest,case='Ninja · gesto, ritual, voz, chamas, repetir, pular',region='NTSC')
def save(name,value):
    (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def state():
    b=bytes(isolated.request(sess,'read',0xc7dc,27)['ram'])
    return dict(hi=b[0],voice=b[1],late=b[2],miss=b[3],vc=b[14],spill=b[15]|b[16]<<8,
                count=b[20]|b[21]<<8,tick=b[22]|b[23]<<8,repeat=b[24],skip=b[25],status=b[26])

def advance(n,key=0):
    return isolated.sequence(sess,[dict(frames=n,p1=key)])

def beginning():
    current=state()
    if current["status"]==1 and 1<current["tick"]<=TOTAL:
        remaining=TOTAL-current["tick"]
        while remaining>0:
            advance(min(remaining,100))
            remaining-=min(remaining,100)
    for _ in range(60):
        v=state()
        if v['status']==1 and v['tick'] in (0,1):return v
        advance(1)
    raise ValueError(('no start',v))

def visual():
    result['initial']=beginning()
    frames=[]
    while True:
        v=state()
        if v['tick']:
            frames.append(v)
        if v['tick'] in (19,33,53,75,103,123,156,170,191,204,228,259,293,303,310,319,345,381,409,445,447,483,523):
            name='campo-%03d'%v['tick']
            info=isolated.capture(sess,name+'.png')
            assert info['rom_sha256']==digest
            shutil.copy2(sess/'evidence'/(name+'.png'),out/(name+'.png'))
            shutil.copy2(sess/'evidence'/(name+'.json'),out/(name+'.json'))
        if v['status']==2 or len(frames)>TOTAL+12:break
        advance(1)
    save('campos.json',frames)
    result['end']=v
    result['worst']=max(((max(profile_vcounter_candidates(b['vc']),default=70),b['tick'],b['vc']) for b in frames))
    result['jumps']=[b['tick'] for a,b in zip(frames,frames[1:]) if a['tick']+1!=b['tick']]
    print('OBS',result,flush=True)
    for start in (CALL,CRY):
        beginning()
        advance(start+21)
        before=state()
        advance(4,16)
        after=state()
        result[f'skip_{start}']=[before,after]
        print('SKIP',before,after,flush=True)
        assert before['status']==1 and start<before['tick']<start+LENGTH
        assert after['status']==2 and after['skip']==1
        advance(1)

def timing():
    start=beginning()
    tag='ritual_fps'
    run=subprocess.run([sys.executable,str(root/'tools/sms_wrapper/measure_runtime_probe.py'),
         '--project',str(project),'--rom',str(candidate),'--session',str(sess),
         '--seconds','4.32','--janelas','2','--out',tag])
    path=project/'out/evidence/sessions'/sess.name/'runtime'/(tag+'.json')
    if path.exists():
        shutil.copy2(path,out/(tag+'.json'))
    end=state()
    result['fps']=[run.returncode,start,end]
    print('FPS',result['fps'],flush=True)
    if end['status']==1:advance(TOTAL-end['tick']+2)

def av():
    current=beginning()
    _,m=isolated.load(sess)
    assert isolated.verify_audio_route(m)
    # Dedicated recording monitor only. It is removed with this session.
    assert m['audio_sink'].startswith('smsforge_')
    monitor=m['audio_sink']+'.monitor'
    subprocess.run(['pactl','set-source-volume',monitor,'200%'],check=True)
    result['monitor']=subprocess.check_output(['pactl','get-source-volume',monitor],text=True)
    with ThreadPoolExecutor(max_workers=1) as recorder:
        work=recorder.submit(record_private_pcm,m['audio_sink'],TOTAL/59.92+1.72)
        time.sleep(.40)
        video=isolated.realtime_video(sess,TOTAL/59.92+.45,'ritual')
        pcm=work.result(timeout=12)
    write_wav(str(out/'emulicious.wav'),pcm)
    assert isolated.verify_audio_route(m)
    shutil.copy2(video['path'],out/'emulicious.mp4')
    save('video.json',video)
    result['audio']=dict(peak=_peak(pcm),sha256=sha256(pcm).hexdigest(),route=m['audio_route'])
    print('AV',current,video['frames'],result['audio'],flush=True)

sess=isolated.start(candidate,ttl=420)
result['session']=sess.name
try:
    visual()
    if 'quick' not in sys.argv:timing()
    av()
finally:
    result['cleanup']=isolated.close_session(sess)
    result['cleanup_state']=isolated.load(sess)[1]['state']
    save('sessao.json',result)
v=result['end']
assert v['status']==2 and v['tick']==TOTAL and v['voice']==2*LENGTH and not any(v[k] for k in ('miss','late','spill'))
assert not result['jumps']
if 'fps' in result:assert result['fps'][0]==0
