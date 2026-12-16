"""Check the fixed HUD corners and the unedited NTSC journey against live captures."""
import hashlib
import json
from pathlib import Path
import struct
import sys

from PIL import Image


def read(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def band(rgb, player):
    # Units digit and HITS, excluding the blank tens cell for a two-hit sequence.
    start=24 if player==0 else 216
    return b''.join(rgb[3*(y*256+start):3*(y*256+start+24)] for y in range(24,32))


def validate_span(changes,fields):
    assert [hp for _,hp in changes]==[100,90,84],changes
    assert fields and fields==list(range(fields[0],fields[-1]+1))
    # Framebuffer callback and MFD1 publication have different phases.
    assert changes[1][0]<fields[0] and abs(changes[2][0]-fields[0])<=4
    assert len(fields)>=36


def deadlines(rows,trace):
    """C7DE counts missed presentation slots. A late submission can still fit in blank."""
    assert len(rows)==len(trace)>1
    events=[]
    previous=trace[0]['missed']
    for i,(b,t) in enumerate(zip(rows,trace)):
        assert len(b)==136 and b[:4]==b'MFD1'
        missed=int.from_bytes(b[110:112],'little')
        assert t['missed']==missed and t['frame']==int.from_bytes(b[128:130],'little')
        loss=(missed-previous)&65535
        previous=missed
        if loss:
            events.append(dict(field=i,missed=loss,logic=b[101],ready=b[102],
                     deadline=b[99],vblank_start=b[107],vblank_end=b[103],tiles=b[84],sat=b[86]))
    intervals=[(b['frame']-a['frame'])&65535 for a,b in zip(trace,trace[1:])]
    assert set(intervals)<=set((0,1))
    assert sum(x['missed'] for x in events)==intervals.count(0)
    return events


def self_check():
    def row(frame,missed):
        b=bytearray(136)
        b[:4]=b'MFD1'
        b[110:112]=missed.to_bytes(2,'little')
        b[128:130]=frame.to_bytes(2,'little')
        return b
    sample=[(65535,65535),(65535,65535),(65535,65535),(0,1)]
    events=deadlines([row(*v) for v in sample],[dict(frame=f,missed=m) for f,m in sample])
    assert len(events)==1 and events[0]['field']==3 and events[0]['missed']==2
    rgb=bytearray(256*192*3)
    rgb[3*(24*256+24)]=1
    rgb[3*(31*256+239)+2]=2
    assert band(rgb,0)==bytes([1])+bytes(575)
    assert band(rgb,1)==bytes(575)+bytes([2])
    changes=[[0,100],[20,90],[60,84]]
    fields=list(range(61,100))
    validate_span(changes,fields)
    for case in ([],fields[:35],fields[:5]+fields[6:],list(range(20,80))):
        try:
            validate_span(changes,case)
        except AssertionError:
            continue
        raise AssertionError('accepted a missing, truncated, interrupted or early counter')
    print('placar: self-check OK')


def check(control, movie):
    a,b=read(control/'session.json'),read(movie/'session.json')
    for item in a,b:
        assert item['closed']=='closed' and item['cleanup']['ok'] and item['bundle']
        assert digest(Path(item['path']))==item['rom_sha256']
    video=b['jornada']['video']
    raw=Path(video['raw_rgb24'])
    assert a['rom_sha256']==b['rom_sha256']==video['rom_sha256']
    assert digest(raw)==video['raw_sha256'] and video['session_id']==b['session']
    sequence=b''.join(bytes((p,q))*n for p,q,n in a['inputs'][a['start_index']:])
    assert sequence==(movie/'jornada.inputs').read_bytes()

    def capture(tag):
        path=control/(tag+'.png')
        assert read(path.with_suffix('.json'))['sha256']==digest(path)
        with Image.open(path) as im:
            assert im.size==(256,192) and im.mode=='RGB'
            return im.tobytes()

    empty=[band(capture('base'),p) for p in range(2)]
    results=[]
    counters=[]
    for p in range(2):
        tag=f'p{p+1}_'
        first=capture(tag+'1hit')
        second=capture(tag+'2hit')
        end=capture(tag+'limpo')
        for idx in (0,1):
            assert band(first,idx)==band(end,idx)==empty[idx]
        assert band(second,1-p)==empty[1-p]
        label=band(second,p)
        assert label!=empty[p]
        counters.append(label)
        assert a['hits'][tag+'2hit']['life']==84
        results.append(dict(player=p+1,column=2+24*p,first_hit_empty=True,cleared=True))
    assert counters[0]==counters[1]
    found=[[],[]]
    with raw.open('rb') as stream:
        for i in range(video['frames']):
            rgb=stream.read(256*192*3)
            assert len(rgb)==256*192*3
            for p in (0,1):
                pixels=band(rgb,p)
                if pixels==counters[p]:
                    found[p].append(i)
                else:
                    assert pixels==empty[p],(p,i,'unexpected HUD cells')
        assert not stream.read(1)
    trace=read(movie/'trajeto.json')
    assert b['jornada']['probe']==0xc770
    rows=[v for _,v in struct.iter_unpack('>Q136s',(movie/'jornada.commits').read_bytes())]
    events=deadlines(rows,trace)
    (movie/'prazos.json').write_text(json.dumps(dict(session=b['session'],rom_sha256=b['rom_sha256'],
                                                      events=events),indent=2)+'\n')
    for p,fields in enumerate(found):
        changes=[]
        for t in trace:
            if t['life'] is None:
                continue
            hp=t['life'][1-p]
            if not changes or changes[-1][1]!=hp:
                changes.append([t['field'],hp])
        validate_span(changes,fields)
        results[p].update(first_field=fields[0],last_field=fields[-1],
                          seconds=fields[0]/video['playback_hz'],life_changes=changes)
    receipt=dict(rom_sha256=b['rom_sha256'],session=b['session'],control=a['session'],
                 inputs_sha256=digest(movie/'jornada.inputs'),labels=results)
    (movie/'placar.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(results)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    if sys.argv[1:]==['--self-check']:self_check()
    else:check(*map(Path,sys.argv[1:]))
