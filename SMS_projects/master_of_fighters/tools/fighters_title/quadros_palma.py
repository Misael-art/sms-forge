"""Check only the opaque pixels of isolated, grounded poses against the captured VDP."""
from hashlib import file_digest
from pathlib import Path
import json
import struct
import sys

from PIL import Image
from forma_alis import OUT
from revise_scene02_alis import raster
from stage_alis_postures import rgb


def count(frame,x0,view):
    return sum(frame[x+x0,y]==rgb(v) for (x,y),v in view.items())


def verify(folder):
    session=json.loads((folder/'session.json').read_text())
    assert session['closed'] and session['state']=='closed'
    gesture=folder.name=='palma_gesto'
    assets=OUT.with_name('alis_gesto') if gesture else OUT
    build='alis60_gesto' if gesture else 'alis60_forma2'
    control=json.loads((OUT.parents[1]/'qa'/build/'controle.json').read_text())
    assert session['rom_sha256']==control['rom']
    rows=list(struct.iter_unpack('>Q136s',(folder/'fight.commits').read_bytes()))
    data=json.loads((assets/'repertoire-pages.json').read_text())
    poses=[raster(f,data['palette']) for f in data['frames']]
    frames={}
    with Path(session['movie']['source']).open('rb') as f:
        assert file_digest(f,'sha256').hexdigest()==session['movie']['rgb_sha256']
        for i,(_,b) in enumerate(rows[:330]):
            if i<38 or b[:4]!=b'MFD1' or b[4]&1 or b[20]!=144 or b[14]!=b[12]:
                continue
            key=2*b[14]+bool(b[17]&32)
            if b[14] not in (0,9,10,11,12,86,87,88,89) or key in frames:
                continue
            if any(old[14]!=b[14] or old[18]!=b[18] for _,old in rows[i-2:i]):
                continue
            f.seek(i*147456)
            image=Image.frombytes('RGB',(256,192),f.read(147456))
            want=poses[key]
            frames[key]=dict(pose=b[14],field=i,x=b[18],same=count(image.load(),b[18],want),opaque=len(want))
            image.save(folder/f'pose-{b[14]}.png')
    report=dict(session=session['session'],rom=control['rom'],frames=list(frames.values()))
    print(report)
    (folder/'quadros.json').write_text(json.dumps(report,indent=2))
    assert {0,10,11}<={r['pose'] for r in frames.values()}
    assert all(r['same']==r['opaque'] for r in frames.values())


if __name__=='__main__':
    if '--self-check' in sys.argv:
        view={(-1,3):27,(0,3):63}
        img=Image.new('RGB',(8,8))
        for (x,y),c in view.items():
            img.putpixel((x+3,y),rgb(c))
        assert count(img.load(),3,view)==2 and count(img.load(),4,view)==0
        print('OK')
    else:
        verify(Path(sys.argv[1]))
