"""Replay diagnostics. Keep the cinematic and the live match as separate intervals."""
import hashlib
import json
import struct
import sys
from pathlib import Path

def windows(rows,start,span,count):
    assert start>=0 and span>0 and count>0 and start+span*count<len(rows), "incomplete VDP windows"
    result=[]
    for i in range(count):
        a=start+span*i
        b=a+span
        n0=int.from_bytes(rows[a][1][30:32],'little')
        n1=int.from_bytes(rows[b][1][30:32],'little')
        seconds=(rows[b][0]-rows[a][0])/1e9
        delta=(n1-n0)&65535
        assert seconds>0 and delta<=span+1
        result.append(dict(start=a,end=b,seconds=seconds,advance=delta,fps=delta/seconds))
    return result

def review(folder,baseline):
    record=json.loads((folder/'session.json').read_text())
    assert record['closed'] and record['state']=='closed'
    assert record['movie']['route']['verified']
    data=(folder/'front.commits').read_bytes()
    rows=list(struct.iter_unpack('>Q38s',data))
    assert len(rows) in (1100,1200) and len(rows)*2==(folder/'front.inputs').stat().st_size
    assert all(r[14:19]==b'SMRT\x01' for _,r in rows)
    start=next(i for i,(_,v) in enumerate(rows) if v[27] in (1,2,3))
    summary=dict(rom_sha256=record['rom_sha256'],session=record['session'],
                 commits_sha256=hashlib.sha256(data).hexdigest(),
                 first_play=start,combat=windows(rows,start,120,2))
    if not baseline:
        # Only compare continuous visible spans. Keep page transfers in the
        # recording, and account for them separately on the full timeline.
        spans={}
        for phase in range(9,15):
            ids=[i for i,(_,v) in enumerate(rows) if v[27]==phase]
            assert ids==list(range(ids[0],ids[-1]+1))
            spans[phase]=[ids[0],ids[-1]]
        assert [spans[k][0]-spans[9][0] for k in (10,11,12)]==[60,120,258]
        assert spans[14][0]-spans[13][0]==144
        assert spans[14][1]-spans[14][0]==155
        measures=[]
        for phase in spans:
            first,last=spans[phase]
            begin=first+([11,11,12,9,1,1][phase-9])
            measures+=windows(rows,begin,last-begin-1,1)
        summary.update(spans=spans,cinematic=measures,
                       whole_intro=windows(rows,spans[9][0],spans[14][1]-spans[9][0],1),
                       spills=max(int.from_bytes(v[25:27],'little') for _,v in rows[:start]),
                       missed=record['observations']['final']['missed'])
    (folder/'cadencia.json').write_text(json.dumps(summary,indent=2)+'\n')
    for key in ('cinematic','whole_intro','combat'):
        print(key,[round(x['fps'],4) for x in summary.get(key,[])])
    return summary

if __name__=='__main__':
    if '--self-check' in sys.argv:
        sample=[(i*20000000,bytes(30)+((65500+i)%65536).to_bytes(2,'little')) for i in range(201)]
        assert [r['fps'] for r in windows(sample,0,100,2)]==[50,50]
        try:
            windows(sample[:-1],0,100,2)
        except AssertionError as exc:
            assert str(exc)=='incomplete VDP windows'
        else:
            raise AssertionError('truncated replay accepted')
        print('OK')
    else:
        report=review(Path(sys.argv[1]),'baseline' in sys.argv)
        assert not report.get('spills') and not report.get('missed')
        for section in ('cinematic','whole_intro','combat'):
            assert all(x['fps']>=58 for x in report.get(section,[])),section
