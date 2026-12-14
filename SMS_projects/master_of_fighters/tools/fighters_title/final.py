"""Mount the verified R17 coda after every draw and hand its last chord to the UI."""
import json
import sys
from struct import pack_into, unpack_from
from pathlib import Path
from pack import P, BANK, OUT, carray, digest, analyze, decode
import tema
from verificar_encontro_fixo import native_records, native_packets

R17='jj_piloto_atuacao_r17'
APPROVED='6726a04f47fe427cbb8e83f82a5ae07c3697312ceb456ed5ef00a740ffcfe226'
V3='3ce2c85542e7fae7ba20c568d31acb958f970319f3d637b8cad43de75298e50b'
DRAW_END=783
CUT=DRAW_END+522
WINDOW=1024
FIRST=149
def relocate(cart):
    banks=[bytearray(WINDOW)]
    frames=[]
    for _,record in list(native_records(cart,CUT))[DRAW_END:]:
        r=bytearray(record)
        if r[5]&2:
            src,ptr,dst,n=unpack_from('<BHHH',r,6)
            start=src*BANK+ptr-0x8000
            assert 0x8000<=ptr<=0xc000-n and n<=BANK-WINDOW
            if len(banks[-1])+n>BANK:banks.append(bytearray(WINDOW))
            pack_into('<BH',r,6,FIRST+len(banks)-1,len(banks[-1]))
            banks[-1].extend(cart[start:start+n])
        frames.append(r)
    resume=FIRST+len(banks)
    banks.append(bytearray(WINDOW))
    for record in frames:
        if len(banks[-1])+len(record)>=BANK:banks.append(bytearray(WINDOW))
        banks[-1].extend(record)
    return resume,b''.join(b.ljust(BANK,b'\0') for b in banks)

def prepare(out,selectors=None):
    out.mkdir(exist_ok=True,parents=True)
    pilot=(P/'out/candidates'/R17/'rom/master_of_fighters.sms').read_bytes()
    base=(P/'out/candidates/fighters_title_3/rom/master_of_fighters.sms').read_bytes()
    assert digest(pilot)==APPROVED and digest(base)==V3
    song=(P/'out/diagnostics'/R17/'jj_piloto_atuacao_psg.psg').read_bytes()
    assert pilot[14*BANK:14*BANK+len(song)]==song
    assert decode(song)[1]==1359
    bridge,loop=tema.score(song,CUT)
    assert bridge[loop:]==(OUT/'pulso.psg').read_bytes()
    assert not analyze(*decode(bridge))[0]
    (out/'ponte-e-tema.psg').write_bytes(bridge)
    ui=(OUT/'fighters_ui.h').read_text()
    header=carray('ui_music',bridge)+f'#define UI_LOOP {loop}u\n#define UI_CLIMAX 1\n'+ui[ui.index('static const unsigned char ui_cold'):]
    if selectors is not None:header+='#define UI_SELECT 1\n'
    (out/'fighters_ui.h').write_text(header)
    resume,closing=relocate(pilot)
    native=(OUT/'mundos_native_data.h').read_text()
    native=native.replace('NATIVE_TOTAL 1346u',f'NATIVE_TOTAL {CUT}u').replace('NATIVE_DRAW_RESUME_BANK 140u',f'NATIVE_DRAW_RESUME_BANK {resume}u')
    (out/'mundos_native_data.h').write_text(native+'#define NATIVE_JJ_PAN 1\n')
    pages=bytes(2*BANK) if selectors is None else selectors
    assert len(pages)==2*BANK
    media=(bytes(WINDOW)+song).ljust(BANK,b'\0')+base[110*BANK:140*BANK]+bytes(4*BANK)+base[144*BANK:147*BANK]+pages+closing
    count=len(media)//BANK
    assert 109+count<=256
    (out/'opening-ui.bin').write_bytes(media)
    manifest=json.loads((OUT/'build.json').read_text())
    tc=manifest['toolchain']
    rel=out.relative_to(P).as_posix()
    tc['include_dirs'][0]=rel
    tc['makesms_extra'][-1]=rel+f'/opening-ui.bin:0:{count}:109'
    (out/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    record=dict(pilot_sha256=APPROVED,base_sha256=V3,source_audio=digest(song),cut=CUT,resume=resume,
                stream_sha256=digest(media),bridge_sha256=digest(bridge),loop_offset=loop,selection=selectors is not None)
    (out/'final.json').write_text(json.dumps(record,indent=2)+'\n')
    print(record)
def verify(out,path):
    record=json.loads((out/'final.json').read_text())
    cart=path.read_bytes()
    pilot=(P/'out/candidates'/R17/'rom/master_of_fighters.sms').read_bytes()
    media=(out/'opening-ui.bin').read_bytes()
    assert digest(media)==record['stream_sha256'] and digest(pilot)==APPROVED
    assert cart[BANK*109:BANK*109+len(media)]==media
    assert (out/'ponte-e-tema.psg').read_bytes() in cart[26*BANK:27*BANK]
    stream=record['resume']*BANK+WINDOW
    assert list(native_packets(cart,CUT-DRAW_END,stream,WINDOW,0))==list(native_packets(pilot,CUT))[DRAW_END:]
    original=(P/'changelog/roms/build_v002/rom.sms').read_bytes()
    assert cart[64*BANK:109*BANK]==original[64*BANK:109*BANK]
    assert cart[110*BANK:140*BANK]==original[110*BANK:140*BANK]
    print(digest(cart), '5 draws, 522 R17 packets including payloads, intro pages and PSG verified')
if __name__=='__main__':
    out=P/'out/diagnostics'/sys.argv[1]
    if len(sys.argv)>2:verify(out,Path(sys.argv[2]))
    else:prepare(out)
