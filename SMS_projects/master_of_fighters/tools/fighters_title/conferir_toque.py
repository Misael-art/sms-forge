"""Measure presses and displayed poses separately from the independent FPS gate."""
from pathlib import Path
import hashlib
import json
import struct
import sys


def inspect(rows, start, end):
    stable=[(i,b) for i,b in enumerate(rows[start:end],start)
            if b[:4]==b'MFD1' and b[5]==74 and not b[4]&1]
    def first(fn):
        return next((i-start for i,b in stable if fn(b)),None)
    moves=[]
    attacking=False
    for i,b in stable:
        if b[10]==1 and not attacking:
            moves.append(b[90])
        attacking=b[10]==1
    normal=moves[0] if moves and moves[0]<12 else None
    result=dict(start=start,moves=moves,attack=first(lambda b:b[10]==1),
                contact=first(lambda b:b[15]!=0))
    if normal is not None:
        ready=18+normal*3
        # The aerial pair shares one designed anticipation cel. A repeat
        # in recovery is a different problem from guessing before the attack.
        windup=ready-3 if normal in (9,11) else ready
        guesses=[(i-start,b[14]) for i,b in stable if i-start<result['attack']]
        result.update(windup=first(lambda b:b[14]==windup),active=first(lambda b:b[14]==ready+1),
                      premature=next((i for i,pose in guesses if 18<=pose<=53),None),
                      wrong_light=first(lambda b:b[14]==ready-3) if normal%2 and normal<8 else None)
    if normal is None:
        result.update(poses=sorted({b[14] for _,b in stable}))
    return result


def measure(folder,drill):
    report=json.loads((folder/'session.json').read_bytes())
    assert report['state']=='closed' and report['closed']['ok'] and not report['closed']['running']
    pad=(folder/'front.inputs').read_bytes()
    rows=[b for t,b in struct.iter_unpack('>Q136s',(folder/'fight.commits').read_bytes())]
    assert len(rows)==1800 and len(pad)==3600
    presses=[i for i,k in enumerate(pad[::2]) if k&48 and not pad[2*i-2]&48]
    events=[]
    for j,start in enumerate(presses):
        end=presses[j+1] if j+1<len(presses) else len(rows)
        event=inspect(rows,start,end)
        event.update(keys=pad[start*2],held_vdp=next((k-start for k in range(start,end)
                     if not pad[k*2]&48),end-start))
        events.append(event)
        print(event)
    data=dict(session=report['session'],rom=report['rom_sha256'],
              inputs=hashlib.sha256(pad).hexdigest(),events=events)
    (folder/'toques.json').write_text(json.dumps(data,indent=2)+'\n')
    if drill:
        assert presses==[65,137,212,283,360,433,510,592,680,770,870,968,1060,1170,1300,1441,1591,1720]
        for i,event in enumerate(events):
            if 14<=i<=16:
                assert not event['moves'],event
                expected={94,95} if i==14 else {83,84,85}
                assert expected.intersection(event['poses']),event
                continue
            # Four VDP fields can include fewer than four gameplay polls.
            if i in (6,7):
                assert event['moves'] in ([2*(i%2)],[2*(i%2)+1]),event
            else:
                expected=(2*(i%2) if i<6 else 1 if i==17 else 2*(i%2)+1)
                assert event['moves']==[expected],event
            assert event['premature'] is None and event['wrong_light'] is None,event
            assert event['windup'] is not None and event['active'] is not None,event
            assert event['windup']<event['active'],event


if __name__=='__main__':
    if '--self-check' in sys.argv:
        b=bytearray(136)
        b[:4]=b'MFD1'
        b[5]=74
        b[14]=18
        rows=[bytes(b)]
        b[10]=b[90]=1
        b[14]=21
        rows.append(bytes(b))
        b[14]=22
        b[15]=1
        rows.append(bytes(b))
        assert inspect(rows,0,3)==dict(start=0,moves=[1],attack=1,windup=1,active=2,
                                      premature=0,wrong_light=0,contact=2)
        print('OK')
    else:
        measure(Path(sys.argv[1]),'drill' in sys.argv)
