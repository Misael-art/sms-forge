"""Compare bridged R17 to the approved NTSC replay at the same VDP ticks."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import numpy as np
from PIL import Image
from conferir_jornada import windows

def read_movie(folder):
    info=json.loads((folder/'session.json').read_text())
    assert info['state']=='closed' and info['movie']['route']['verified']
    assert info['observations']['alerta']['tick']==515
    source=Path(info['movie']['source'])
    with source.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==info['movie']['rgb_sha256']
    return info,np.memmap(source,mode='r',dtype=np.uint8).reshape(-1,192,256,3)

def compare(old,new):
    zeros=[i for i,x in enumerate(old) if not x.any()]
    black=[i for i,x in enumerate(new) if not x.any()]
    differences=[i for i,x in enumerate(old) if i not in zeros and not np.array_equal(x,new[i])]
    return zeros,black,differences

def check(folder):
    reference=folder.parent/'jjfilm2'
    original,old=read_movie(reference)
    assert original['rom_sha256']=='fff38c2731418945db8b16afabe963db0ea3855b7adcd5a0094608eb36ae8d0a'
    proof=json.loads((reference/'r17.json').read_text())
    assert not proof['different'] and proof['source_sha256']==original['movie']['rgb_sha256']
    info,new=read_movie(folder)
    start=proof['first']
    end=start+522
    assert start==269 and len(new)>end
    rows=list(struct.iter_unpack('>Q38s',(folder/'front.commits').read_bytes()))
    assert all(v[14:19]==b'SMRT\x01' for _,v in rows)
    previous,blank,different=compare(old[start:end],new[start:end])
    assert info['observations']['final']['tick']==1305
    result=dict(session=info['session'],rom_sha256=info['rom_sha256'],reference=original['rom_sha256'],
                previous_black=previous,blank=blank,changed_visible=different,unchanged=522-len(previous)-len(different),
                spills=max(int.from_bytes(v[25:27],'little') for _,v in rows),
                fps=windows(rows,start,250,2))
    for t in (5,30,138,151,252,270,422,480):
        Image.fromarray(new[start+t]).save(folder/f'jj-{t}.png')
    (folder/'continuidade.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(previous),len(blank),len(different),result['spills'],result['fps'])
    assert len(previous)==86 and not blank and not different and not result['spills']
    assert all(58<=w['fps']<=61 for w in result['fps'])

if __name__=='__main__':
    if '--self-check' in sys.argv:
        assert compare(np.array([[0],[1],[2]]),np.array([[1],[0],[2]]))==([0],[1],[1])
        print('OK')
    else:
        check(Path(sys.argv[1]))
