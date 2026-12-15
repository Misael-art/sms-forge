"""Exercise the title and all navigation on the candidate in one private Emulicious session."""
from pathlib import Path
import json
import re
import shutil
import sys
import subprocess
import time
import struct
from session_bridge import isolated
from capture_audio import RATE,write_wav,_peak

P=Path(__file__).resolve().parents[2]
ROOT=P.parents[1]
isolated.DEFAULT_ROOT=ROOT/'.runtime/qa'
base=P/'out/candidates'/sys.argv[1]
rom=(P/'out/rom' if 'nominal' in sys.argv else base/'rom')/'master_of_fighters.sms'
climax='climax' in sys.argv
grid='grid' in sys.argv
bridges='bridges' in sys.argv
motion='motion' in sys.argv
fight='fight' in sys.argv
forma='forma' in sys.argv
if forma:
    assert fight and 'training' in sys.argv and 'long' in sys.argv
    assert 'movie' in sys.argv and 'hayato' not in sys.argv
journey=fight or 'journey' in sys.argv
hayato='hayato' in sys.argv
dest=P/'out/qa/fighters_title'/sys.argv[2]
dest.mkdir(parents=True,exist_ok=False)
sha=isolated.sha(rom)
assert sha==json.loads((base/'build_record.json').read_text())['rom_sha256']
sym=(base/'obj/master_of_fighters.map').read_text()
def at(s):
    return int(re.search(r'([0-9A-F]{8})  _'+s+r'\s',sym)[1],16)
report=dict(rom_sha256=sha,observations={},inputs=[])
def save():
    (dest/'session.json').write_text(json.dumps(report,indent=2)+'\n')

def play(n,key=0,console=0):
    if n<=0:return
    report['inputs'].append([n,key,console])
    isolated.sequence(session,[dict(frames=n,p1=key,console=console)])

def ram(address,n):
    return bytes(isolated.request(session,'read',address,n)['ram'])

def state():
    b=ram(0xc7d2,38)
    c=ram(at('chapter'),19)
    return dict(scene=b[27],frame=int.from_bytes(b[30:32],'little'),tick=int.from_bytes(b[32:34],'little'),
                spill=int.from_bytes(b[25:27],'little'),low=b[0],high=b[10],unready=b[37],
                missed=ram(at('mof_ui_missed'),1)[0],row=ram(at('mof_ui_row'),1)[0],
                mode=c[0],music=c[1],rounds=c[2],phase=c[5],timer=c[7],hero=c[18])

def snap(tag,scene=None,row=None):
    info=isolated.capture(session,tag+'.png')
    assert info['rom_sha256']==sha
    for suffix in ('.png','.json'):
        shutil.copy2(session/'evidence'/(tag+suffix),dest/(tag+suffix))
    current=state()
    report['observations'][tag]=current
    print(tag,current,flush=True)
    save()
    if scene is not None:assert current['scene']==scene
    if row is not None:assert current['row']==row
    return current

def press(key,wait=18):
    play(4,key)
    play(wait)

def fps(name):
    cmd=[sys.executable,str(ROOT/'tools/sms_wrapper/measure_runtime_probe.py'),'--project',str(P),
         '--rom',str(rom),'--session',str(session),'--seconds','3.55','--janelas','2','--out',name]
    rc=subprocess.run(cmd).returncode
    path=P/'out/evidence/sessions'/session.name/'runtime'/(name+'.json')
    shutil.copy2(path,dest/path.name)
    report[name]=json.loads(path.read_text())['fps_janelas']
    save()
    assert rc==0

def opening():
    # Probe goes through both original scenes and only then switches to phase 4.
    assert at('mof_mundos_tick')==0xc7f2 and at('mof_min_vline')==0xc7d2
    if 'shortcuts' in sys.argv:
        play(54)
        snap('studio',15)
        play(136,16)
        snap('projeto',16)
        play(14)
        play(95,32)
        snap('abertura',4)
        play(12)
        play(84,16)
        snap('titulo',5)
        play(10)
        press(32,24)
        snap('menu',6,0)
        return
    play(1190)
    s=state()
    print('opening',s,flush=True)
    assert s['scene']==4 and 0<s['tick']<500
    if journey or motion:
        press(16,68)
        snap('titulo',5)
        press(16,36)
        snap('menu',6,0)
        if motion:return
        if 'isolated-sfx' in sys.argv:
            assert forma
            for _ in range(4):press(2)
            press(16)
            snap('ajustes',7,0)
            press(8)
            assert not snap('sem-musica',7,0)['music']
            press(32)
            snap('volta-opcoes',6,4)
            press(2)
        if 'training' in sys.argv:
            for _ in range(3):press(2)
        if 'versus' in sys.argv:
            for _ in range(2):press(2)
        press(16,36)
        if hayato:press(8,36)
        snap('selection',8,7 if hayato else 0)
        return
    if climax:
        play(515-s['tick'])
        snap('alerta',4)
        if movie:return
        play(210)
        snap('encontro',4)
        play(71)
        snap('guarda',4)
        if full:fps('jj_fps')
        for goal,tag in [(1237,'carga'),(1248,'disparo'),(1270,'clarao'),(1304,'fim-jj')]:
            play(goal-state()['tick'])
            a=state() if goal>1261 else snap(tag,4)
            if goal>1261:report['observations'][tag]=a
            assert a['tick']==goal and not a['spill'] and not a['unready']
        return
    play(1260-s['tick'])
    snap('duelo',4)

def interactive():
    if motion:
        press(16,68)
        snap('alis',8,0)
        press(8,56)
        snap('hayato',8,7)
        if full:fps('grade_fps')
        press(4,5)
        press(32,32)
        snap('cancelada',6,0)
        press(16,60)
        current=snap('retorno',8,0)
        assert not current['spill'] and not current['missed']
        return
    play(160)
    s=snap('titulo',5)
    assert s['tick']==(1305 if climax else 1346) and not s['unready']
    if full:fps('titulo_fps')
    play(37,32)
    play(12)
    snap('menu-por-2',6,0)
    press(32)
    snap('retorno',5)
    play(40,16)
    play(25)
    snap('menu-por-1',6,0)
    if full:fps('menu_fps')
    for i in range(1,5):
        press(2)
        snap(['','historia','versus','training','options'][i],6,i)
    press(16)
    snap('ajustes',7,0)
    press(8)
    assert not snap('sem-musica',7,0)['music']
    press(16)
    press(2)
    press(4)
    a=snap('um-round',7,1)
    assert a['music'] and a['rounds']==1
    press(8)
    press(32)
    snap('volta-opcoes',6,4)
    press(2)
    snap('circular',6,0)
    for name in ['arcade','historia','versus','training']:
        press(16,34)
        snap('seletor-'+name,8 if grid else None,0 if grid else None)
        if grid:
            press(8,35)
            a=snap('hayato-'+name,8,7)
            assert not a['spill'] and not a['missed']
            if name=='arcade' and full:fps('grade_fps')
            press(4,35)
            snap('alis-'+name,8,0)
            if name=='historia':
                press(16,80)
                snap('labirinto')
                press(32,60)
                snap('retorno-prologo',8,0)
            if name=='training':
                press(2,35)
                snap('treino-hayato',8,7)
        if name=='training':break
        press(32,30)
        assert state()['scene']==6
        press(2)
    press(16,180)
    a=snap('treino-livre')
    if grid:assert a['hero']==0
    assert a['mode']==3 and a['timer']==60 and a['phase']==2
    play(85,8)
    press(16)
    a=snap('treino-acao')
    assert a['timer']==60
    press(50,48)
    snap('volta-treino',6,3)
    press(32)
    play(4,0,2)
    play(1180)
    assert state()['scene']==4
    play(40,16)
    play(32)
    snap('pulo-mantido',5)
    press(32)
    snap('depois-de-pular',6,0)
    press(16,36)
    press(16,170)
    a=snap('arcade-cpu')
    if grid:assert a['hero']==1
    assert a['mode']==2 and a['phase']==2

def record():
    # Private monitor and VDP replay, with the probe recorded on each field.
    if fight:
        assert at('mof_duel_trace')==0xc770
        press(16,790)
        snap('round')
    _,meta=isolated.load(session)
    assert isolated.verify_audio_route(meta)
    source=meta['audio_sink']+'.monitor'
    assert source.startswith('smsforge_')
    subprocess.run(['pactl','set-source-volume',source,'175%'],check=True)
    # The R3 selection and confirmation can put the first playable frame
    # at 888. Keep a neutral tail for both complete 120-field windows.
    count=1200 if journey else 1800
    duration=count+50 if journey else 2030
    inputs=bytearray(count*2)
    commands=[]
    if fight:
        count=1800 if 'long' in sys.argv else 660
        duration=count+24
        inputs=bytearray(count*2)
        # Real VDP frames. Two directional taps, strong, magic, retreat, jump.
        pattern=[(55,4,22),(86,8,4),(95,8,5),(107,16,17),(130,2,5),(135,6,5),
                 (140,36,9),(222,4,28),(260,9,13),(278,32,10),(340,16,3),
                 (375,32,4),(410,2,4),(414,10,4),(418,24,9),(509,4,18),
                 (540,2,5),(551,2,5),(556,16,13)]
        if 'long' in sys.argv:
            # Second exchange: pressure, block, jump and return from both sides.
            pattern.extend([(650,8,14),(669,16,4),(692,32,15),(750,6,35),
                (793,2,6),(802,9,16),(823,32,13),(896,16,16),
                (920,2,4),(924,6,4),(928,36,7),(1005,4,31),
                (1040,2,5),(1051,2,6),(1057,16,15),(1135,1,12),
                (1154,16,15),(1210,8,5),(1220,8,6),(1234,32,18),
                (1300,4,25),(1333,2,4),(1337,10,4),(1341,24,7),
                (1410,6,22),(1440,16,4),(1467,32,4),(1520,8,4),
                (1528,8,6),(1543,16,16),(1600,2,5),(1605,8,4),
                (1609,2,4),(1613,24,10),(1710,4,28),(1755,9,14)])
        if 'training' in sys.argv:
            # Charge only through legal contacts, then test QCB+2 at close range.
            pattern=[(50,4,34),(89,8,3),(95,8,3),(121,16,18),
                     (215,8,22),(241,16,18),(335,8,22),(361,16,18),
                     (455,8,22),(481,16,18),(580,8,26),
                     (611,2,4),(615,6,4),(619,36,9),
                     (778,4,32),(821,9,13),(839,32,16),
                     (943,8,28),(979,16,18),(1085,8,24),(1115,16,18),
                     (1210,8,22),(1245,16,19),(1350,8,24),
                     (1380,2,5),(1385,6,5),(1390,36,9),
                     (1570,4,35),(1610,8,5),(1620,8,6),
                     (1648,2,5),(1653,10,5),(1658,24,8)]
        if forma:
            # VDP time. Pause in neutral, crouch and guard. Then short and held
            # contacts, a sweep, a jump and two legal quarter-circle commands.
            pattern=[(131,2,78),(234,6,53),(335,4,31),(380,8,3),(386,8,3),
                     (417,8,45),(471,16,3),(537,8,25),(570,16,18),
                     (665,8,24),(700,32,3),(787,8,22),(818,32,22),
                     (935,8,26),(969,2,10),(979,34,22),(1095,9,13),
                     (1116,32,13),(1216,8,37),(1260,2,5),(1265,6,5),
                     (1270,36,11),(1430,4,38),(1494,8,3),(1500,8,3),
                     (1530,8,33),(1575,2,6),(1581,10,6),(1587,24,9),
                     (1695,4,29),(1734,2,42)]
        if 'toque' in sys.argv:
            assert forma and 'contacts' not in sys.argv
            # Controller-only drill. The short forward edges must be
            # distinct from a neutral tap, QCF+1 and a held button.
            pattern=[(65,16,1),(137,32,1),(212,16,2),(283,32,2),
                     (360,16,3),(433,32,3),(510,16,4),(592,32,4),
                     (680,16,9),(770,32,10),(870,24,2),(968,40,2),
                     (1060,16,47),(1170,32,48),
                     (1290,2,5),(1295,10,5),(1300,24,3),
                     (1430,2,5),(1441,18,2),
                     (1580,2,5),(1591,18,12),(1720,24,2)]
        if 'contacts' in sys.argv:
            assert forma
            # Pressure drill separate from the pose study, including Myau.
            pattern=[]
            for start in (55,875):
                for n in range(4):
                    t=start+120*n
                    pattern.extend([(t,8,23),(t+27,16,18)])
                pattern.extend([(start+490,8,23),(start+521,2,5),(start+526,6,5),
                                (start+531,36,10),(start+705,8,18),(start+732,32,18)])
        for base_tick in ([0] if 'long' in sys.argv else range(0,count,580)):
            for t,k,n in pattern:
                for j in range(base_tick+t,min(count,base_tick+t+n)):inputs[2*j]=k
    elif bridges:
        assert climax
        count,duration=908,934
        inputs=bytearray(count*2)
    elif motion:
        count,duration=600,640
        inputs=bytearray(count*2)
        # Enter Arcade, alternate at rest, reverse twice before landing.
        commands=[(14,16),(122,8),(213,4),(290,8),(303,4),(320,8)]
        if hayato:commands.append((403,16))
        else:commands.extend([(384,4),(401,16)])
    elif journey and 'baseline' in sys.argv:
        commands=[(70,16),(226,4),(260,8),(295,16),(354,1)]
    elif journey:
        commands=[(70,16),(902,4),(936,8),(971,16),(1030,1)]
    elif grid:
        commands=[(976,16),(1072,16),(1235,8),(1400,4),(1545,2),(1655,32),(1730,32)]
    elif climax:
        commands=[(1080,32),(1160,2),(1230,2),(1300,2),(1370,2),(1440,16),(1510,2),(1570,4),(1620,8),(1670,32),(1730,32)]
    else:commands=[(594,32),(695,2),(760,2),(825,2),(926,2),(1000,16),(1102,2),
                (1150,4),(1218,8),(1284,32),(1344,2),(1424,32)]
    for t,k in commands:
        for n in range(t,t+6):inputs[2*n]=k
    origin=at('PSGMusicStatus') if forma else (0xc770 if fight else 0xc7d2)
    size=0xc7f8-origin
    assert 0<size<=256
    if forma:
        assert at('PSGMusicStart')==origin+1 and at('PSGSFXStart')==origin+38
        report['audio_probe']=origin
    spool=session/'evidence'
    (spool/'front.inputs').write_bytes(inputs)
    pcm=spool/'front.pcm'
    with pcm.open('xb') as f:
        rec=subprocess.Popen(['parec','-d',source,'--raw','--format=s16le',f'--rate={RATE}',
                              '--channels=1','--latency-msec=30'],stdout=f)
        try:
            start=time.monotonic()
            while pcm.stat().st_size<.4*RATE:
                assert rec.poll() is None and time.monotonic()-start<6
                time.sleep(.03)
            lead=pcm.stat().st_size//2
            first=isolated.request(session,'record-start','front','vdp-replay',origin,size)['first_frame']
            try:
                while isolated.request(session,'status')['frame']<first+duration:
                    assert time.monotonic()-start<48
                    time.sleep(.14)
            finally:
                stop=isolated.request(session,'record-stop')
            time.sleep(.35)
        finally:
            if rec.poll() is None:rec.terminate()
            rec.wait(timeout=3)
    assert isolated.verify_audio_route(meta)
    b=pcm.read_bytes()
    write_wav(str(dest/'captura.wav'),b)
    log=(spool/'front.commits').read_bytes()
    assert len(log)==count*(size+8) and stop['recorded_frames']>=duration
    if forma:
        (dest/'audio.commits').write_bytes(log)
        log=b''.join(row[:8]+row[-136:] for row in
                     (log[i:i+8+size] for i in range(0,len(log),8+size)))
    if fight:
        (dest/'fight.commits').write_bytes(log)
        log=b''.join(row[:8]+row[-38:] for row in (log[i:i+144] for i in range(0,len(log),144)))
    samples=list(struct.iter_unpack('>Q38s',log))
    for ext in ('inputs','commits'):shutil.copy2(spool/('front.'+ext),dest)
    if fight:(dest/'front.commits').write_bytes(log)
    video=spool/'front.rgb'
    assert video.stat().st_size==stop['recorded_frames']*256*192*3
    report['movie']=dict(first=first,count=stop['recorded_frames'],hz=stop['nominal_hz'],
        seconds=stop['capture_elapsed_ns']/1e9,elapsed=(samples[-1][0]-samples[0][0])/1e9,lead_samples=lead,peak=_peak(b),
        source=str(video),rgb_sha256=isolated.sha(video),wav_sha256=isolated.sha(dest/'captura.wav'),
        scenes=sorted(set(r[27] for _,r in samples)),route=meta['audio_route'])
    print(report['movie'],flush=True)
    if bridges:
        snap('final',5)
        assert {4,5}<=set(report['movie']['scenes'])
        return
    if motion:
        result=snap('final')
        assert result['hero']==int(not hayato) and result['scene'] in (9,10,11)
        assert {6,8,9,10}<=set(report['movie']['scenes'])
        assert not result['missed'] and not result['spill']
        return
    if journey:
        result=snap('final')
        assert result['phase']==2 and result['hero']==int(not hayato)
        if fight:
            assert 3 in report['movie']['scenes']
            return
        required={8,3} if 'baseline' in sys.argv else {8,9,10,11,12,13,14,3}
        assert required<=set(report['movie']['scenes'])
        if full:fps('fight_fps')
        return
    snap('final',5)
    assert {4,5,6,8 if grid else 7}<=set(report['movie']['scenes'])

full='full' in sys.argv
movie='movie' in sys.argv
session=isolated.start(rom,ttl=360,enable_audio=movie,sms_fm=False)
report['session']=session.name
try:
    opening()
    if 'shortcuts' in sys.argv:pass
    elif movie:record()
    else:interactive()
    if 'nominal' in sys.argv and movie and journey:
        # Emulicious rewrites its ini on exit. Seal the actual final
        # framebuffer with the configuration used to capture it.
        bundle=isolated.publish(session,'final.png',P/'out/evidence/sessions')
        ok,reason=isolated.check_bundle(bundle)
        assert ok,reason
        report['framebuffer_bundle']=str(bundle.relative_to(P))
finally:
    report['closed']=isolated.close_session(session)
    report['state']=isolated.load(session)[1]['state']
    save()
