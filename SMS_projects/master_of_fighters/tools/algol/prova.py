"""One isolated session. Full shot cadence, both overlays, real-time probe and AV."""
import sys, json, time, shutil, subprocess as sp
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from capture_audio import record_private_pcm,write_wav,_peak
from session_bridge import isolated as em
from measure_worst_frame import profile_vcounter_candidates

p=Path(__file__).resolve().parents[2]
root=p.parents[1]
em.DEFAULT_ROOT=root/'.runtime/qa'
rom=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
if 'review' not in sys.argv:
    out.mkdir(exist_ok=False,parents=True)
digest=em.sha(rom)
report=dict(rom_sha256=digest,region='NTSC')
def save(k,obj):
    (out/(k+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def state():
    b=bytes(em.request(s,'read',0xc7dc,30)['ram'])
    def word(i):return b[i]+256*b[i+1]
    return dict(magic=b[4:9].hex(),hi=b[0],miss=b[3],vc=b[14],spill=word(15),
                count=word(20),tick=word(22),loop=b[24],alt=b[25],status=b[26],pose=b[27],target=b[28],requested=b[29])
def step(n,key=0):
    while n>0:
        count=min(96,n)
        em.sequence(s,[dict(frames=count,p1=key)])
        n-=count
def begin():
    v=state()
    if v['status']==1 and 1<v['tick']<930:step(930-v['tick'])
    for _ in range(110):
        v=state()
        if v['status']==1 and v['tick']==1:return v
        step(1)
    raise RuntimeError(v)
def capture(name):
    meta=em.capture(s,name+'.png')
    assert meta['rom_sha256']==digest
    for ext in ['.png','.json']:shutil.copy2(s/'evidence'/(name+ext),out/(name+ext))
def cadence():
    begin()
    frames=[]
    for j in range(945):
        v=state()
        frames.append(v)
        if v['tick'] in (25,48,70,125,157,180,262,279,378,409,475,514,578,590,680,779,813,848,856,884,910):
            capture('f%03d'%v['tick'])
        if v['status']==2 or v['tick']==930:break
        step(1)
    save('campos',frames)
    report['end']=v
    report['jumps']=[(v['tick'],w['tick']) for v,w in zip(frames,frames[1:]) if w['tick']!=v['tick']+1]
    report['worst']=max((max(profile_vcounter_candidates(i['vc']),default=70),i['tick'],i['vc']) for i in frames)
    print('cadence',report,flush=True)

def roster():
    seen=[]
    for actor in [1,2,3,4,5,6,7,8,0]:
        begin()
        step(3,32 if actor==1 else 24)
        assert state()['requested']==actor
        step(852)
        v=state()
        assert v['tick']==856 and v['target']==actor and v['alt']==(actor==1),v
        assert v['spill']==v['miss']==0
        capture('alvo'+str(actor))
        seen.append(v)
        if actor==0:
            step(4,4)
            assert state()['target']==0 and state()['requested']==8
        print('defender',actor,v['tick'],v['hi'],flush=True)
    report['targets']=seen
    save('elenco',seen)
def fps():
    report['before']=begin()
    tag='algol_fps'
    run=sp.run([sys.executable,str(root/'tools/sms_wrapper/measure_runtime_probe.py'),
        '--project',str(p),'--rom',str(rom),'--session',str(s),'--seconds','7.32',
        '--janelas','2','--out',tag])
    report['after']=state()
    file=p/'out/evidence/sessions'/s.name/'runtime'/(tag+'.json')
    if file.exists():shutil.copy2(file,out/'fps.json')
    report['fps_exit']=run.returncode
    print('fps',report['before'],report['after'],flush=True)
def av():
    begin()
    _,m=em.load(s)
    assert em.verify_audio_route(m) and m['audio_sink'].startswith('smsforge_')
    with ThreadPoolExecutor(max_workers=1) as rec:
        future=rec.submit(record_private_pcm,m['audio_sink'],17.5)
        time.sleep(.42)
        video=em.realtime_video(s,16.04,'algol')
        pcm=future.result(timeout=25)
    assert em.verify_audio_route(m)
    write_wav(str(out/'monitor.wav'),pcm)
    report['audio']=dict(peak=_peak(pcm),digest=sha256(pcm).hexdigest(),route=m['audio_route'])
    save('video',video)
    shutil.copy2(video['path'],out/'nativo.mp4')
    print('av',video['frames'],report['audio'],flush=True)
if 'review' in sys.argv:
    report=json.loads((out/'sessao.json').read_text())
    assert report['closed']=='closed' and report['rom_sha256']==digest and 'targets' in report
else:
    s=em.start(rom,ttl=420)
    report['session']=s.name
    try:
        if 'roster' in sys.argv:
            roster()
        elif 'performance' in sys.argv:
            begin()
            # Warm the realtime runner once before the two measured windows.
            em.request(s,'run')
            time.sleep(1.2)
            em.request(s,'pause')
            fps()
        else:
            cadence()
            if 'fast' not in sys.argv:
                begin()
                em.request(s,'run')
                time.sleep(1.1)
                em.request(s,'pause')
                fps()
                av()
    finally:
        report['cleanup']=em.close_session(s)
        report['closed']=em.load(s)[1]['state']
        save('sessao',report)
if 'end' in report:
    assert report['end']['tick']==930 and not report['end']['miss'] and not report['end']['spill']
    assert not report['jumps']
if 'after' in report:
    assert not report['after']['miss'] and not report['after']['spill']
    assert report['after']['loop']==report['before']['loop'] and not report['fps_exit']

if 'targets' in report:
    from PIL import Image
    import numpy as np
    sheet=Image.new('RGB',(768,576))
    proof={}
    # Compare the face area on the ROM to each actor's own indexed drawing.
    # At tick 856 the callback shows field 854, i.e. +6 px recoil.
    for v in report['targets']:
        actor=v['target']
        meta=json.loads((out/f'alvo{actor}.json').read_text())
        assert meta['session_id']==report['session'] and meta['rom_sha256']==digest
        assert meta['sha256']==em.sha(out/f'alvo{actor}.png')
        actual=Image.open(out/f'alvo{actor}.png').convert('RGB')
        shot=Image.open(p/f'out/diagnostics/algol_sms04/cel{actor+10}.png').convert('RGB')
        region=(65,9,145,56)
        x,y=22,40
        expected=np.array(shot.crop(region))
        shown=np.array(actual.crop((x+65,y+9,x+145,y+56)))
        # Slash / radial SAT overlaps this crop. The underlying pose is unique.
        same=np.all(shown==expected,axis=2)
        proof[actor]=float(same.mean())
        sheet.paste(actual,((actor%3)*256,actor//3*192))
    sheet.save(out/'defensores.png')
    save('rostos',proof)
    print('face match',proof,flush=True)
    assert min(proof.values())>.88 and len(proof)==9
