"""Palma art and PSG diagnostics. Requires the actual linked ROM and replay."""
from pathlib import Path
import json
import re
import struct
import sys
import wave

from hashlib import sha256

from audit_psg_quality import audit_one
from audit_sprite_line_sim import simulate
from forma_alis import P, BASE, OUT, COSTUME, pieces
from pack_alis_matchup import score
from revise_scene02_alis import raster
from stage_alis_postures import rgb
from PIL import Image


def sha(raw):
    return sha256(raw).hexdigest()


def metrics(view):
    top=min(y for x,y in view)
    hair=sum(v in (1,6) and y<top+13 for (x,y),v in view.items())
    return dict(top=top,sole=max(y for x,y in view),opaque=len(view),hair=hair,
                components=len(list(pieces(view))))


def flip(view):
    return {(-x-1,y):v for (x,y),v in view.items()}


def plate(target, variants, ids, zoom):
    # One common baseline and pivot. No per-pose crop or fit-to-cell.
    image=Image.new('RGB',(len(ids)*54,len(variants)*64),(110,144,164))
    for j,views in enumerate(variants):
        for i,pose in enumerate(ids):
            for (x,y),v in views[pose].items():
                assert -27<=x<27 and 86<=y<148
                image.putpixel((54*i+27+x,64*j+60+y-144),rgb(v))
    image.resize((image.width*zoom,image.height*zoom),Image.Resampling.NEAREST).save(target)


def art(cart,folder):
    receipt=json.loads((OUT/'origem.json').read_text())
    for f,digest in receipt['sources'].items():
        assert sha((P/f).read_bytes())==digest,f
    assert sha(cart[2*16384:26*16384])==receipt['pack']
    before=json.loads(BASE.read_bytes())
    after=json.loads((OUT/'repertoire-pages.json').read_bytes())
    assert len(after['frames'])==len(before['frames'])==392
    palette=after['palette']
    assert palette==before['palette'] and len(set(palette[1:]))==15
    views=[[raster(f,plan['palette']) for f in plan['frames']] for plan in (before,after)]
    a,b=views
    sizes=[]
    for i,f in enumerate(after['frames']):
        old=before['frames'][i]
        assert all(f[k]==old[k] for k in ('name','player','right','count','address','bank','spill_tiles'))
        assert len(f['background_pixels'])==len(old['background_pixels'])
        assert metrics(b[i])['components']<=metrics(a[i])['components'],i
        if i<196:
            assert {k:COSTUME.get(v,v) for k,v in b[i].items()}==b[i+196],i
        # Twice the same pose, with the two slots horizontally separated.
        sprites=[dict(x=x+center,y=y,tile=j) for center in (76,174)
                 for j,(x,y,_) in enumerate(f['sprite_cells'])]
        report=simulate(dict(sprite_size='8x8',sprites=sprites))
        assert not report['violations'],report
        sizes.append([report['sprites'],report['peak_per_line']])
    def diff(views):
        return [i for i in range(98) if flip(views[2*i+1])!=views[2*i]]
    assert not diff(b)
    ids=[0,9,10,11,30,37,14,86]
    plate(folder/'posturas.png',[a[1:196:2],b[1:196:2]],ids,4)
    plate(folder/'trajes.png',[b[1:196:2],b[197::2]],ids,4)
    return dict(rom=sha(cart),pack=receipt['pack'],sprites=max(x for x,y in sizes),
                scanline=max(y for x,y in sizes),scope='static actor pair, same pose, no effects',
                variants=len(b),asymmetric=[diff(a),diff(b)],ids=ids,
                measures={i:[metrics(a[2*i+1]),metrics(b[2*i+1])] for i in range(98)})


def sound(base,cart,folder):
    archive=P.parents[1]/'.runtime/downloads'
    fm,_,fm_meta=score(archive,'FM')
    psg,_,psg_meta=score(archive,'PSG')
    start=61*16384
    assert cart[start:start+len(fm)+len(psg)]==fm+psg
    address=0x8000+len(fm)
    symbols=(base/'obj/duel_audio.sym').read_text()
    noi=(base/'obj/master_of_fighters.noi').read_text()
    def linked(s):
        return int(re.search(r'^DEF _'+s+r' (0x[0-9a-fA-F]+)$',noi,re.M)[1],16)
    assert cart[linked('mof_duel_sprite_palette'):linked('mof_duel_sprite_palette')+16]==bytes(json.loads(BASE.read_bytes())['palette'])
    rel=dict(re.findall(r'^\s*0 _([a-z_0-9]+)\s+([0-9A-F]+) [GR]+$',symbols,re.M))
    offset=linked('mof_duel_audio_tick')-int(rel['mof_duel_audio_tick'],16)
    tracks={offset+int(v,16):k for k,v in rel.items() if k.startswith('mof_sfx_') or k.endswith('_cue')}
    assert len(tracks)==13,tracks
    files=folder/'psg'
    files.mkdir(exist_ok=True)
    theme=files/'music_battle.psg'
    theme.write_bytes(psg)
    audit={'Battle':audit_one(theme)}
    for loc,k in tracks.items():
        stream=cart[loc:cart.index(b'\x00',loc,loc+80)+1]
        file=files/('sfx_'+k+'.psg')
        file.write_bytes(stream)
        audit[k]=audit_one(file)
    return dict(FM=fm_meta,PSG=psg_meta,theme=address,tracks=tracks,audit=audit)


def playback(path,bank,muted):
    meta=json.loads((path/'session.json').read_text())
    assert meta['closed'] and meta['state']=='closed' and meta['movie']['route']['verified']
    assert meta['rom_sha256']==bank['rom']
    width=0xc7f8-meta['audio_probe']
    rows=list(struct.iter_unpack('>Q%ds'%width,(path/'audio.commits').read_bytes()))
    assert len(rows)==1800
    fight=b''.join(struct.pack('>Q',t)+b[-136:] for t,b in rows)
    assert fight==(path/'fight.commits').read_bytes()
    def word(b,i):
        return int.from_bytes(b[i:i+2],'little')
    music=bank['theme']
    cues={int(k):v for k,v in bank['tracks'].items()}
    active=[]
    played=[]
    last=None
    for i,(_,b) in enumerate(rows):
        if b[0] and word(b,1)==music:
            active.append((i,word(b,3)-music,b[7],list(b[11:15])))
        cue=word(b,38) if b[37] else None
        if cue is not None and cue!=last:
            played.append((i,cues.get(cue,hex(cue))))
        last=cue
    assert bool(active)!=muted
    assert played
    stable=[(i,b[-136:]) for i,(_,b) in enumerate(rows) if i>35 and b[-136:-132]==b'MFD1' and not b[-132]&1]
    contacts=[(i,b[15],b[48]) for i,b in stable if b[15] or b[48]]
    assert sha((path/'captura.wav').read_bytes())==meta['movie']['wav_sha256']
    with wave.open(str(path/'captura.wav')) as f:
        assert f.getsampwidth()==2 and f.getnchannels()==1
        data=f.readframes(f.getnframes())
    pcm=memoryview(data).cast('h')
    report=dict(sha=bank['rom'],session=meta['session'],music_active=len(active),
                music_bounds=[active[0],active[-1]] if active else [],
                wraps=[n[0] for l,n in zip(active,active[1:]) if l[1]-n[1]>3000],
                peak=max(map(abs,pcm)),clipped=sum(abs(v)>=32767 for v in pcm),
                events=played,contacts=contacts,poses=sorted({b[14] for _,b in stable}))
    (path/'palma.json').write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k!='contacts'})


def main(args):
    if args==['--self-check']:
        sample={(0,111):1,(1,111):6,(0,143):1}
        assert flip(flip(sample))==sample and (-1,111) in flip(sample)
        assert metrics(sample)==dict(top=111,sole=143,opaque=3,hair=2,components=2)
        print('OK')
        return
    base=P/'out/candidates'/args[0]
    folder=P/'out/qa'/args[0]
    folder.mkdir(exist_ok=True)
    cart=(base/'rom/master_of_fighters.sms').read_bytes()
    assert sha(cart)==json.loads((base/'build_record.json').read_text())['rom_sha256']
    out=folder/'controle.json'
    if len(args)==1:
        report=art(cart,folder)
        report.update(sound(base,cart,folder))
        out.write_text(json.dumps(report,indent=2))
        print(report['asymmetric'],report['measures'][10],report['scanline'],report['sprites'])
        for k,v in report['audit'].items():
            print(k,v['veredito'],v['violacoes'])
    else:
        bank=json.loads(out.read_text())
        assert bank['rom']==sha(cart)
        playback(P/'out/qa/fighters_title'/args[1],bank,'isolated-sfx' in args)


if __name__=='__main__':
    if sys.argv[1:2]==['alis60_gesto']:
        OUT=OUT.with_name('alis_gesto')
    main(sys.argv[1:])
