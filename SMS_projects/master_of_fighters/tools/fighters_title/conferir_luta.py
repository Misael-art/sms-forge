"""Check live Palma playback. The captured video rate is not the gameplay rate."""
from pathlib import Path
import hashlib
import json
import struct
import sys
from conferir_jornada import windows


def segments(rows, start):
    """Partition the entire controlled interval, including the remainder."""
    n = len(rows) - 1 - start
    assert n >= 360
    result = []
    for i in range(3):
        a = start + n*i//3
        b = start + n*(i+1)//3
        result.extend(windows(rows, a, b-a, 1))
    return result


def peak(live, offset):
    return max(int.from_bytes(b[offset:offset+2], 'little') for _,b in live)


def inspect(folder):
    meta = json.loads((folder/'session.json').read_text())
    assert meta['closed'] and meta['state']=='closed' and meta['movie']['route']['verified']
    raw = (folder/'fight.commits').read_bytes()
    records = list(struct.iter_unpack('>Q136s', raw))
    rows = [(t,b[-38:]) for t,b in records]
    assert len(rows)*2 == (folder/'front.inputs').stat().st_size
    assert rows == list(struct.iter_unpack('>Q38s', (folder/'front.commits').read_bytes()))
    assert all(b[14:19]==b'SMRT\x01' for t,b in rows)
    start = next(i for i,(_,b) in enumerate(rows) if b[27] in (1,2,3))
    live = records[start:]
    # MFD1 is written across multiple instructions. Discard torn snapshots
    # for interpreting actions only. FPS still includes every VDP interval.
    stable = [(i,b) for i,(_,b) in enumerate(records)
              if i>=start and b[:4]==b'MFD1' and b[5]==74 and not b[4]&1 and (b[16] or b[49])]
    events = []
    last = None
    for i,b in stable:
        state = (b[9], b[10], b[43], b[16], b[49], b[15], b[48])
        if state != last:
            events.append(dict(field=i, keys=b[9], state=[b[10],b[43]],
                               life=[b[16],b[49]], contact=[b[15],b[48]],
                               requested=[b[12],b[45]], displayed=[b[14],b[47]],
                               x=[b[18],b[51]], y=[b[20],b[53]]))
            last = state
    # Keep full replay windows too. Round initialization resets telemetry.
    end = next((i for i,b in stable if not b[16] or not b[49]),len(rows)-1)
    report = dict(rom_sha256=meta['rom_sha256'], session=meta['session'],
                  sha256=hashlib.sha256(raw).hexdigest(), first_play=start,
                  combat=segments(rows,start),
                  before_ko=segments(rows[:end+1],start) if end-start>=360 else [],
                  missed=peak(live,110),
                  delayed=peak(live,104),
                  spill=peak(live,123),
                  render_fault=max(b[106] for t,b in live),
                  commands=sorted(set(b[9] for i,b in stable)),
                  life=[[min(b[i] for j,b in stable), max(b[i] for j,b in stable)]
                        for i in (16,49)])
    print(report)
    report['events'] = events
    (folder/'luta.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    if '--self-check' in sys.argv:
        sample=[(i*20000000,bytes(30)+((65500+i)%65536).to_bytes(2,'little')) for i in range(602)]
        measures=segments(sample,0)
        assert all(abs(r['fps']-50)<1e-8 for r in measures)
        assert sum(r['advance'] for r in measures)==601 and measures[-1]['end']==601
        assert peak([(0,b'\x75\x02'),(1,bytes(2))],0)==629
        print('OK')
    else:
        result=inspect(Path(sys.argv[1]))
        fps=[w['fps'] for w in result['combat'] + result['before_ko']]
        assert not result['spill'] and not result['render_fault']
        assert min(fps)>=58 and max(fps)<=61 and max(fps)-min(fps)<=2
        assert not result['missed'] and not result['delayed']
