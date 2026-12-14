"""Prepare indexed menu pages and a private manifest from the v002 owner record."""
import json
from hashlib import sha256
from struct import pack
from pathlib import Path
from PIL import Image,ImageDraw
from letreiro import page,caption
from tema import score,CUT
from make_duel_scene02_assets import planar
from audit_psg_quality import analyze,decode

P=Path(__file__).resolve().parents[2]
OUT=P/'out/diagnostics/fighters_title'
OPEN=P/'out/diagnostics/abertura_oficial_encontros'
BASE=P/'changelog/roms/build_v002'
BANK=16384
PALETTE=[0,16,33,52,57,62,63,2,3,7,11,15,32,36,48,60]
HOT=[0,2,3,11,57,62,15,2,3,7,11,15,7,36,48,60]
def carray(name,data):
    return 'static const unsigned char '+name+'[]={\n'+''.join(
        ','.join(map(str,data[k:k+24]))+',\n' for k in range(0,len(data),24))+'};\n'

def icons():
    # The SAT always points at the first six patterns, in every page.
    for i in range(6):
        im=Image.new('L',(8,8))
        d=ImageDraw.Draw(im)
        if i<4:
            d.line((3,3-i,3,3+i),4)
            d.line((3-i,3,3+i,3),4)
            if i>1:
                d.line((2,2,4,4),5)
                d.line((2,4,4,2),5)
            d.point((3,3),11)
        else:
            d.polygon(((0,0),(3,0),(7,3),(3,7),(0,7),(3,3)),11)
            if i==5:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        yield planar(im.tobytes())

def tileset(which):
    im=page(which)
    slots=list(icons())
    cache={}
    def tile(pic,x,y):
        a=pic.crop((x,y,x+8,y+8))
        key=a.tobytes()
        if key not in cache:
            idx=len(slots)
            slots.append(planar(key))
            for i in range(4):
                variant=a
                if i&1:variant=variant.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if i&2:variant=variant.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                cache.setdefault(variant.tobytes(),idx|(i<<9))
        return cache[key]
    def row(pic,y,alt=False):
        return b''.join(pack('<H',tile(pic,x,y)|(2048 if alt else 0)) for x in range(0,256,8))
    pnt=b''.join(row(im,y,which==0 and y>=112) for y in range(0,192,8))
    header=''
    if which:
        src=[]
        for k in range(5 if which==1 else 3):
            y=64+(24 if which==1 else 40)*k
            for selected in (False,True):
                src.append(row(im,y,selected)+row(im,y+8,selected))
        header+=carray('ui_rows'+str(which),b''.join(src))
        if which==2:
            values=[]
            for text in ('DESLIGADA','LIGADA','1 ROUND','2 ROUNDS'):
                val=Image.new('L',im.size)
                caption(val,text,0,10)
                values.append(row(val,0))
            header+=carray('ui_values',b''.join(values))
        else:
            hints=[row(im,176),row(im,184)]
            val=Image.new('L',im.size)
            caption(val,'SAIR DO TREINO  BAIXO E 1 E 2',0,5)
            hints.extend([row(val,0),row(val,8)])
            header+=carray('ui_help',b''.join(hints))
    data=b''.join(slots)
    print('Page',which,'patterns',len(slots))
    assert len(slots)<=448
    return (pack('<H',len(data))+bytes(PALETTE)+data+pnt).ljust(BANK,b'\xff'),header,len(slots)

def digest(b):return sha256(b).hexdigest()
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    prior=json.loads((P/'doc/decisions/2026-12-13_abertura_oficial_sorteio.json').read_text())
    base=(BASE/'rom.sms').read_bytes()
    assert digest(base)==prior['rom_sha256']
    song=(OPEN/'mundos.psg').read_bytes()
    assert digest(song)==prior['psg_sha256']
    scoredata,loop=score(song)
    theme=scoredata[loop:]
    for name,stream in [('pulso',theme),('ponte-e-tema',scoredata)]:
        (OUT/(name+'.psg')).write_bytes(stream)
        problems,_,metrics=analyze(*decode(stream))
        assert not problems,problems
        (OUT/(name+'.json')).write_text(json.dumps(metrics,indent=2))
    header=carray('ui_music',scoredata)+f'#define UI_LOOP {loop}u\n'
    header+=carray('ui_cold',PALETTE)+carray('ui_hot',HOT)
    blobs=bytearray()
    counts=[]
    for i in range(3):
        blob,extra,count=tileset(i)
        header+=extra
        blobs+=blob
        counts.append(count)
    (OUT/'fighters_ui.h').write_text(header)
    (OUT/'ui.bin').write_bytes(blobs)
    # Retire the old title bank only. Keep every battle panel byte-identical.
    (OUT/'panels.bin').write_bytes(base[27*BANK:39*BANK])
    manifest=json.loads((BASE/'build_manifest.json').read_text())
    tc=manifest['toolchain']
    rel=OUT.relative_to(P).as_posix()
    tc['mapper_code_banks']['SMSBANK_TITLE']=26
    tc['defines']['MOF_MUNDOS_OFFICIAL']=2
    tc['include_dirs'].insert(0,rel)
    # Cut at the music cue before the old temporary wordmark.
    data=(OPEN/'mundos_native_data.h').read_text()
    assert '#define NATIVE_TOTAL 1571u' in data
    (OUT/'mundos_native_data.h').write_text(data.replace('#define NATIVE_TOTAL 1571u',f'#define NATIVE_TOTAL {CUT}u'))
    extras=tc['makesms_extra']
    extras[extras.index('out/diagnostics/hayato_versus_h1b/panels.bin:0:13:26')]=rel+'/panels.bin:0:12:27'
    # The local makesms accepts eight merged input blocks. Keep the last
    # allocation contiguous and verify its actual bytes in the finished ROM.
    assert extras[-1]=='out/diagnostics/abertura_oficial_encontros/mundos-oficial.bin:0:35:109'
    opening=(OPEN/'mundos-oficial.bin').read_bytes()
    assert opening==base[109*BANK:144*BANK]
    (OUT/'opening-ui.bin').write_bytes(opening+blobs)
    extras[-1]=rel+'/opening-ui.bin:0:38:109'
    (OUT/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    receipt=dict(origin='Original typography, menu graphics and PSG by RetroDev Studio project. Opening cadence retained from build v002.',base=digest(base),
        source={str(x.relative_to(P)):digest(x.read_bytes()) for x in [*sorted(Path(__file__).parent.glob('*.py')),P/'tools/alis_lettering.py',OPEN/'mundos.psg']},
        colors=PALETTE,patterns=counts,music=digest(scoredata),pages=digest(blobs),
        music_loop=loop,loop_fields=1536,opening_cut=CUT)
    (OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
