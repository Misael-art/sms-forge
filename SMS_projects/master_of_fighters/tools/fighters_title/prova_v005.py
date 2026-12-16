"""Private Emulicious replay for v005. Inputs only, with live reads and framebuffer captures."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys, re, time, json, shutil, subprocess
P=Path(__file__).resolve().parents[2]
ROOT=P.parents[1]
W=ROOT/'tools/sms_wrapper'
sys.path[:0]=[str(W),str(P/'tools')]
from session_bridge import isolated as em
from capture_audio import record_private_pcm, write_wav, _peak
from duel_probe import decode, RECORD_BYTES
em.DEFAULT_ROOT=ROOT/'.runtime/qa'
base,out=map(lambda v:Path(v).resolve(),sys.argv[1:3])
args=sys.argv[3:]
rom=(P/'out' if 'official' in args else base)/'rom/master_of_fighters.sms'
sha=em.sha(rom)
assert sha==json.loads((base/'build_record.json').read_text())['rom_sha256']
sym=(base/'obj/master_of_fighters.map').read_text()
def addr(name):
    return int(re.search(r'([0-9A-F]{8})  _'+name+r'\s',sym)[1],16)
out.mkdir(exist_ok=False,parents=True)
report=dict(rom_sha256=sha,path=str(rom),inputs=[],states={})
def save():
    em.atomic(out/'session.json',report)
def ram(a,n):
    return bytes(em.request(s,'read',a,n)['ram'])
def ctl(*steps):
    report['inputs'].extend(steps)
    em.sequence(s,[dict(frames=n,p1=a,p2=b) for a,b,n in steps])
def play(n,key=0):
    if n>0:
        ctl((key,0,n))
def press(key,n=24):
    ctl((key,0,5),(0,0,n))
def state():
    b=ram(0xc7d2,38)
    ch=ram(addr('chapter'),19)
    m=ram(0xc900,122)
    return dict(scene=b[27],frame=int.from_bytes(b[30:32],'little'),tick=int.from_bytes(b[32:34],'little'),
        spill=int.from_bytes(b[25:27],'little'),lo=b[0],hi=b[10],vc=b[24],
        missed=ram(addr('mof_ui_missed'),1)[0],row=ram(addr('mof_ui_row'),1)[0],
        chapter=list(ch),cel=m[84],stun=m[13],backend=ram(addr('mof_battle_backend'),1)[0])
def snap(name):
    a=state()
    deck=ram(addr('PSGMusicStatus'),40)
    a.update(active=deck[0],song=int.from_bytes(deck[1:3],'little'),sfx=int.from_bytes(deck[38:40],'little'))
    report['states'][name]=a
    meta=em.capture(s,name+'.png')
    assert meta['rom_sha256']==sha
    for ext in ('.png','.json'):
        shutil.copy2(s/'evidence'/(name+ext),out/(name+ext))
    save()
    print(name,a,flush=True)
    return a
def fps(tag,seconds):
    run=subprocess.run([sys.executable,str(W/'measure_runtime_probe.py'),'--project',str(P),
        '--rom',str(rom),'--session',str(s),'--seconds',str(seconds),'--janelas','2','--out',tag])
    path=P/'out/evidence/sessions'/s.name/'runtime'/(tag+'.json')
    if path.is_file():
        shutil.copy2(path,out/path.name)
        report[tag]=json.loads(path.read_text())['fps_janelas']
    report[tag+'_rc']=run.returncode
    save()
def loop_audio(tag,frames):
    from array import array
    from capture_audio import RATE
    _,m=em.load(s)
    assert em.verify_audio_route(m) and m['audio_sink'].startswith('smsforge_')
    seconds=frames/59.92274340431231
    start=state()
    with ThreadPoolExecutor(max_workers=1) as rec:
        recording=rec.submit(record_private_pcm,m['audio_sink'],seconds+1.65)
        time.sleep(.42)
        em.request(s,'run')
        time.sleep(seconds+.55)
        em.request(s,'pause')
        pcm=recording.result(timeout=5)
    assert em.verify_audio_route(m)
    end=state()
    write_wav(str(out/(tag+'-monitor.wav')),pcm)
    samples=array('h',pcm)
    first=next(i for i,y in enumerate(samples) if abs(y)>20)
    count=round(seconds*RATE)
    assert first+count<len(samples)
    wav=out/(tag+'.wav')
    write_wav(str(wav),samples[first:first+count].tobytes())
    check=subprocess.run([sys.executable,str(W/'audit_audio.py'),'--wav',str(wav)],capture_output=True,text=True)
    print(tag,first,check.stdout,flush=True)
    report[tag]=dict(start=start,end=end,frames=frames,offset=first,check=check.returncode,
                     output=check.stdout,sha256=em.sha(wav),route=m['audio_route'])
    save()
def av(tag,seconds):
    _,m=em.load(s)
    assert em.verify_audio_route(m) and m['audio_sink'].startswith('smsforge_')
    with ThreadPoolExecutor(max_workers=1) as rec:
        future=rec.submit(record_private_pcm,m['audio_sink'],seconds+1.6)
        time.sleep(.42)
        vid=em.realtime_video(s,seconds,tag)
        pcm=future.result(timeout=seconds+5)
    assert em.verify_audio_route(m)
    shutil.copy2(vid['path'],out/(tag+'.mp4'))
    write_wav(str(out/(tag+'.wav')),pcm)
    report[tag]=dict(video=vid,peak=_peak(pcm),route=m['audio_route'])
    save()
def duel():
    raw=ram(0xc770,RECORD_BYTES)
    for _ in range(5):
        if not raw[4]&1:break
        play(1)
        raw=ram(0xc770,RECORD_BYTES)
    return decode(raw)
def gesture(player,dirs,button,hold=4):
    f=8 if duel()['p'+str(player+1)]['facing_right'] else 4
    steps=[]
    for i,d in enumerate(dirs):
        last=i==len(dirs)-1
        pad={'f':f,'b':12^f,'d':2,'-':0,'x':2|f}[d] | (button if last else 0)
        steps.append((0 if player else pad,pad if player else 0,hold if last else 4))
    ctl(*steps)
def title():
    if 'full' in args:
        play(1190)
        a=state()
        assert a['scene']==4,a
        play(1170-a['tick'])
        snap('jj')
        if 'av' in args:
            av('abertura',5.7)
        else:
            play(78)
            snap('disparo')
            play(57)
            for _ in range(55):
                if state()['scene']==5:break
                play(1)
            for goal,tag in [(41,'logo'),(62,'pausa'),(75,'subida'),(83,'creditos')]:
                play(goal-state()['frame'])
                snap(tag)
            play(30)
    else:
        play(54)
        play(84,16)
        play(50)
    a=snap('titulo')
    assert a['scene']==5 and not a['missed'] and not a['spill']
    if 'loops' in args:loop_audio('tema-titulo',1536)
    if 'fps' in args:
        fps('title_fps',3.6)
    press(16,36)
    assert snap('menu')['scene']==6
def match():
    # Versus, one round. Both controllers are real, with no scripted AI.
    for k in (1,16,2,4,32,1,1):press(k)
    a=snap('versus')
    assert a['scene']==6 and a['row']==2 and a['chapter'][2]==1
    press(16,45)
    assert snap('selecao')['scene']==8
    press(16,130)
    snap('encontro')
    for i in range(54):
        a=state()
        if a['chapter'][5]==2 and a['backend']:break
        if i==9:snap('palma')
        play(18)
    a=snap('luta')
    assert a['chapter'][5]==2 and a['backend']==(2 if 'fm' in args else 1)
    if 'loops' in args:loop_audio('palma-title',1632)
    if 'av' in args:av('musica',6.5)
    if 'fps' in args:fps('arena_fps',3.6)
def guardians():
    for p in (0,1):
        for _ in range(12):
            hp=duel()['p'+str(2-p)]['life']
            print('cast',p,hp,state()['chapter'][9:11],flush=True)
            if hp<25:break
            gesture(p,'d-d',16,16)
            play(78)
        assert 0<hp<25
    ctl((0,8,45),(0,0,14))
    gesture(1,'fbf',16)
    play(28)
    assert snap('tontura')['stun']
    gesture(1,'dxfdxf',32)
    for _ in range(120):
        if state()['scene']==17:break
        play(1)
    a=state()
    deck=ram(addr('PSGMusicStatus'),40)
    a.update(active=deck[0],song=int.from_bytes(deck[1:3],'little'),sfx=int.from_bytes(deck[38:40],'little'))
    report['states']['entrada']=a
    assert a['scene']==17
    if 'av' in args:
        av('guardioes',16.6)
    elif 'fps' in args:
        fps('algol_fps',6.5)
        snap('golpe')
        play(215)
    else:
        samples=[]
        for i in range(940):
            b=ram(0xc7dc,22)
            if b[17]!=17:break
            samples.append([i,int.from_bytes(b[20:22],'little'),b[14],int.from_bytes(b[15:17],'little')])
            if i+1 in (48,157,262,378,475,578,680,779,856,910):
                snap('cel%03d'%(i+1))
            play(1)
        em.atomic(out/'campos.json',samples)
        assert len(samples)>=928 and all(b[1]-a[1]==1 for a,b in zip(samples,samples[1:]))
        assert samples[-1][3]==samples[0][3]
    for _ in range(95):
        if state()['frame']>=a['frame']+933:break
        play(2)
    v=snap('retorno')
    assert v['frame']>=a['frame']+933 and v['cel']==0
    for _ in range(56):
        if state()['chapter'][5]==3:break
        play(2)
    play(6)
    ch=snap('resultado')['chapter']
    assert ch[4]==1 and ch[5]==3 and ch[13]==1,ch
if __name__=='__main__':
    s=em.start(rom,ttl=420,sms_fm='fm' in args)
    report['session']=s.name
    try:
        title()
        match()
        if 'music-only' not in args:guardians()
        if 'official' in args and 'fps' not in args:
            bundle=em.publish(s,'luta.png' if 'music-only' in args else 'resultado.png',P/'out/evidence/sessions')
            ok,reason=em.check_bundle(bundle)
            assert ok,reason
            report['bundle']=str(bundle.relative_to(P))
    finally:
        report['cleanup']=em.close_session(s)
        report['closed']=em.load(s)[1]['state']
        save()
        assert report['closed']=='closed'
