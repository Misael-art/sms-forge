"""V005. Trace actual inputs, PSGlib and the VDP, without patching the ROM."""
import shutil
import struct
import subprocess
import time

import prova_v005 as r
from capture_audio import RATE, write_wav, _peak
from prova_v005 import em, args, out, report, addr, play, press, snap, state, save


def record():
    # Begin on the first world. Hold 2 across the cut, release before pressing 1.
    # Swap to Hayato, then back to Alis. The opponent in this build is Alis/Eco.
    count=1790
    commands=[(85,32,27),(268,16,6),(328,16,6),(475,8,6),(586,4,6),(681,16,6)]
    inputs=bytearray(count*2)
    for t,k,n in commands:
        for j in range(t,t+n):
            inputs[2*j]=k
    origin=addr('PSGMusicStatus')
    size=0xc7f8-origin
    assert 0<size<=256 and addr('PSGMusicStart')==origin+1
    rows=record_pads(inputs,origin,commands)
    check_cuts(rows,report["jornada"]["cuts"])


def record_pads(inputs,origin,commands):
    """Store both pads, the RAM range ending at C7F8, framebuffer and isolated PCM."""
    count=len(inputs)//2
    size=0xc7f8-origin
    assert len(inputs)==2*count and 0<size<=256
    spool=r.s/'evidence'
    (spool/'jornada.inputs').write_bytes(inputs)
    _,m=em.load(r.s)
    assert em.verify_audio_route(m) and m['audio_sink'].startswith('smsforge_')
    pcm=spool/'jornada.pcm'
    with pcm.open('xb') as f:
        rec=subprocess.Popen(['parec','-d',m['audio_sink']+'.monitor','--raw','--format=s16le',
                              f'--rate={RATE}','--channels=1','--latency-msec=30'],stdout=f)
        try:
            start=time.monotonic()
            while pcm.stat().st_size<.45*RATE:
                assert rec.poll() is None and time.monotonic()-start<6
                time.sleep(.03)
            lead=pcm.stat().st_size//2
            first=em.request(r.s,'record-start','jornada','vdp-replay',origin,size)['first_frame']
            try:
                while em.request(r.s,'status')['frame']<first+count+12:
                    assert time.monotonic()-start<45
                    time.sleep(.10)
            finally:
                stop=em.request(r.s,'record-stop')
            time.sleep(.45)
        finally:
            if rec.poll() is None:rec.terminate()
            rec.wait(timeout=3)
    assert em.verify_audio_route(m)
    data=pcm.read_bytes()
    write_wav(str(out/'jornada.wav'),data)
    for ext in ('inputs','commits'):
        shutil.copy2(spool/('jornada.'+ext),out)
    video=spool/'jornada.rgb'
    frames=stop['recorded_frames']
    assert frames>=count and video.stat().st_size==frames*256*192*3
    rows=list(struct.iter_unpack(f'>Q{size}s',(out/'jornada.commits').read_bytes()))
    assert len(rows)==count
    cuts=[]
    for i,(_,b) in enumerate(rows):
        phase=b[-11]
        if not cuts or cuts[-1][1]!=phase:
            cuts.append((i,phase))
    report['jornada']=dict(video=dict(rom_sha256=r.sha,session_id=r.s.name,raw_rgb24=str(video),
        raw_sha256=em.sha(video),frames=frames,playback_hz=stop['nominal_hz']),inputs=commands,
        probe=origin,lead=lead,peak=_peak(data),route=m['audio_route'],cuts=cuts)
    print('Cortes',cuts,flush=True)
    save()
    return rows


def check_cuts(rows,cuts):
    # No cadence borrowed from the opening, even for the first visible frame.
    logo=[int.from_bytes(b[1:3],'little') for _,b in rows if b[-11]==5]
    assert len(logo)>130 and len(set(logo))==1
    assert {4,5,6,8,12,13,14}<=set(phase for _,phase in cuts)
    for phase in (8,9,10,11,12,13,14):
        window=[(stamp,b) for stamp,b in rows if b[-11]==phase]
        if not window:continue
        assert not any(int.from_bytes(b[-13:-11],'little') for _,b in window),phase
    assert state()['chapter'][5]==2 and state()['backend']==1


def route():
    if 'movie' in args:
        play(1190)
        assert snap('abertura')['scene']==4
        record()
        return
    before=16 if 'heart' in args else 15
    play(340 if before==16 else 54)
    assert snap('inicio')['scene']==before
    play(60,32 if before==16 else 16)
    play(12)
    a=snap('titulo')
    assert a['scene']==5 and not a['missed'] and not a['spill'] and a['active']
    if 'loops' in args:r.loop_audio('tema-titulo',1536)
    if 'fps' in args:r.fps('titulo_fps',3.6)
    press(16,36)
    assert snap('menu')['scene']==6
    press(16,65)
    b=snap('selecao')
    assert b['scene']==8 and b['active'] and b['song']!=a['song']
    if 'loops' in args:r.loop_audio('selecao-tema',640)
    if 'fps' in args:r.fps('grade',3.6)
    press(8,55)
    snap('hayato')
    press(32,35)
    c=snap('volta')
    assert c['scene']==6 and c['song']==a['song']
    press(16,65)
    if 'hayato' in args:press(8,55)
    press(16,12)
    assert snap('confirmacao')['scene']==8
    play(60)
    for goal,tag in [(107,'versus'),(218,'olhos'),(354,'porto'),(419,'palma'),
                    (490,'fala1'),(555,'fala2'),(623,'round'),(651,'tres'),
                    (676,'dois'),(700,'um'),(724,'luta')]:
        for _ in range(6):
            a=state()
            if a['tick']>=goal:break
            play(goal-a['tick'])
        a=snap(tag)
        assert a['tick']==goal and not a['missed'] and not a['spill'],a
    play(60)
    a=snap('arena')
    assert a['chapter'][5]==2 and a['backend']==(2 if 'fm' in args else 1)
    if 'loops' in args:r.loop_audio('palma-title',1632)
    if 'fps' in args:r.fps('arena_fps',3.6)


if __name__=='__main__':
    r.s=em.start(r.rom,ttl=360,sms_fm='fm' in args)
    report['session']=r.s.name
    try:
        route()
        snap('final')
        if 'fps' not in args:
            bundle=em.publish(r.s,'final.png',r.P/'out/evidence/sessions')
            ok,reason=em.check_bundle(bundle)
            assert ok,reason
            report['bundle']=str(bundle.relative_to(r.P))
    finally:
        report['cleanup']=em.close_session(r.s)
        report['closed']=em.load(r.s)[1]['state']
        save()
        assert report['closed']=='closed'
