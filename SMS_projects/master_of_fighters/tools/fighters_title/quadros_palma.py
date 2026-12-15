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


def attack_report(rows, poses, source):
    '''Sample every requested attack, including repeats and partial occlusion.
    The VDP and MFD1 are sampled at different points during publication.
    Report raw matches at the recorded pivot, without seeking a better frame.
    '''
    samples=[]
    held=longest=0
    for i,(_,b) in enumerate(rows):
        if i and b[128:130]==rows[i-1][1][128:130]:
            held+=1
            longest=max(held,longest)
        else:
            held=0
        if b[:4]!=b'MFD1' or b[4]&1 or b[10]!=1:
            continue
        sample=dict(field=i,request=b[12],shown=b[14],x=b[18],y=b[20],contact=b[15])
        samples.append(sample)
        if b[12]!=b[14]:
            continue
        key=2*b[14]+bool(b[17]&32)
        source.seek(i*147456)
        image=Image.frombytes('RGB',(256,192),source.read(147456))
        view=poses[key]
        points=[(x+b[18],y+b[20]-144,v) for (x,y),v in view.items()]
        visible=[(x,y,v) for x,y,v in points if 0<=x<256 and 0<=y<192]
        same=sum(image.getpixel((x,y))==rgb(v) for x,y,v in visible)
        sample.update(opaque=len(points),on_screen=len(visible),same=same)
    return dict(scope='MFD1 attack samples, same VDP field, including effects and overlap',
                repeated_intervals_max=longest, samples=samples)


def verify(folder, cel_build=None):
    session=json.loads((folder/'session.json').read_text())
    assert session['closed'] and session['state']=='closed'
    gesture=folder.name=='palma_gesto'
    assets=OUT.with_name('alis_gesto') if gesture else OUT
    build='alis60_gesto' if gesture else 'alis60_forma2'
    cel = cel_build is not None or folder.name.startswith('palma_cel')
    if cel:
        assets=OUT.with_name('alis_cel')
        build=cel_build or folder.name.replace('palma_','alis60_')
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
        if cel:
            moves=attack_report(rows,poses,f)
            moves.update(session=session['session'],rom=control['rom'])
            (folder/'golpes.json').write_text(json.dumps(moves,indent=2)+'\n')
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
        from io import BytesIO
        row=bytearray(136)
        row[:4]=b'MFD1'
        row[10]=1
        row[18]=3
        row[20]=144
        screen=Image.new('RGB',(256,192))
        screen.paste(img)
        blocked=bytearray(row)
        blocked[12]=1
        test=attack_report([(0,row),(1,blocked)],[view],BytesIO(screen.tobytes()))
        assert test['samples'][0]['same']==2 and 'same' not in test['samples'][1]
        assert test['repeated_intervals_max']==1
        print('OK')
    else:
        import argparse
        parser=argparse.ArgumentParser()
        parser.add_argument('folder',type=Path)
        parser.add_argument('--cel-build',help='Cel asset receipt for a separately named nominal replay')
        args=parser.parse_args()
        if args.cel_build is not None and not args.cel_build.replace('_','').isalnum():
            parser.error('Expected a build name')
        verify(args.folder,args.cel_build)
