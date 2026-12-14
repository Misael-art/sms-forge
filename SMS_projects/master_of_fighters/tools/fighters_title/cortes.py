"""Reschedule the R17 video writes without moving the PSG, poses or strike cues."""
from struct import pack,unpack_from
from pathlib import Path
import json
import numpy as np
from pack import BANK,P,digest
from verificar_encontro_fixo import native_records

# The previous frame remains visible throughout these swaps.
DUELS = ((128,140),(140,152),(240,253),(264,272),(272,282),
         (384,396),(408,416),(416,424))
# The camera pan, frontal and charging cels reuse almost the entire VDP.
CUTS = ((0,10),(16,26),(122,128),(158,166),(222,229),(232,240),
        (290,300),(378,384),(430,438))
OLD = P/'out/candidates/journey_04/rom/master_of_fighters.sms'
EXPECTED = '10bdc1e70651d8a6218b0b78c06f83f7f17ef920a2b0497c356a709ebd309520'

def extract(cart,record):
    k=6
    runs=[]
    if record[5]&2:
        bank,src,dst,n=unpack_from('<BHHH',record,k)
        pos=bank*BANK+src
        runs.append((dst,cart[pos:pos+n]))
        k+=7
    for _ in range(record[3]):
        dest,n=unpack_from('<HB',record,k)
        k+=3
        runs.append((dest,record[k:k+n]))
        k+=n
    return runs,record[k:]

def write(dest,data):
    assert 0<len(data)<254
    return pack('<BH',len(data),dest|0x4000)+data

def hidden(data,phase):
    # During a full VRAM rebuild the VDP still outputs its border colour.
    # Pace a low-contrast indigo streak through the incoming blue background.
    out=bytearray(write(0xc010,bytes((16,32,36,37))))
    for row in range(29):
        line=(row-3*phase)%22
        ink={0:1,1:2,2:1,7:1,12:1,13:1,14:2,15:1}.get(line,0)
        out.extend((255,ink))
        if data:
            address,block=data.pop(0)
            out.extend(write(address,block))
            if len(block)<60:out.extend((254,round(21*(64-len(block))/13)))
        else:
            out.extend((254,110))
    out.extend((255,0,0))
    return out

def changes(vram,planned,front):
    later=vram.copy()
    for addr,data in planned:
        later[addr:addr+len(data)]=data
    # Preserve the previous visible map and all of its patterns.
    indices=np.flatnonzero(np.frombuffer(vram,'u1')!=np.frombuffer(later,'u1'))
    assert not any(i//32 in front for i in indices)
    groups=np.split(indices,np.where(np.diff(indices)>6)[0]+1)
    return [(int(g[0]),later[g[0]:g[-1]+1]) for g in groups if len(g)]

def distribute(runs,n):
    # Coalesce differences, split at a per-field cycle limit, never cross
    # into a pattern referenced by the current exposure.
    for budget in range(2400,10100,120):
        queue=list(runs)
        chunks=[]
        for _ in range(n):
            left=budget
            part=bytearray()
            while queue and left>220:
                address,data=queue.pop(0)
                size=min(240,(left-108)//21,len(data))
                part.extend(write(address,data[:size]))
                left-=108+size*21
                if size<len(data):
                    queue.insert(0,(address+size,data[size:]))
            chunks.append(part+b'\x00')
        if not queue:return chunks,budget
    raise ValueError((n,sum(len(x) for _,x in runs),len(runs)))

def build(out,first):
    cart=OLD.read_bytes()
    assert digest(cart)==EXPECTED
    rows=[r for _,r in native_records(cart,522,157*BANK+1024,1024)]
    assert {i for i,r in enumerate(rows) if r[5]&4}=={a for a,_ in CUTS}|{138,151,252,270,280,395,414,422}
    raw=[extract(cart,r) for r in rows]
    frames=rows.copy()
    banks=[bytearray(1024)]
    def store(payload):
        if len(banks[-1])+len(payload)>=BANK:banks.append(bytearray(1024))
        bank=first+len(banks)-1
        pos=len(banks[-1])
        banks[-1].extend(payload)
        return bank,pos

    def schedule(i,body,flags):
        r=rows[i]
        assert not r[1] and not r[5]&1
        suffix=raw[i][1]
        ref=pack('<BHHH',*store(body),65535,len(body))
        # FC is reserved for the pan. F8 marks a visible staged transfer.
        frames[i]=bytes([13+len(suffix),0xf8 if not flags else 0,0,0,r[4],
                         (r[5]&192)|2|(flags&4)])+ref+suffix

    state=bytearray(16384)
    snapshots={}
    protected={}
    table=0x3000
    for i,r in enumerate(rows):
        for a,b in raw[i][0]:
            state[a:a+len(b)]=b
        if r[1] in (0xfd,0xff,0xf9,0xfb):table=0x3000 if r[1] in (253,249) else 0x3800
        if i in {a for a,b in DUELS}:
            snapshots[i]=state.copy()
            protected[i]=set(np.frombuffer(state[table:table+1536],'<u2')&511)|set(range(table//32,(table+1536)//32))
    report={'duels':[],'cuts':[],'source':EXPECTED}
    for a,b in DUELS:
        runs=changes(snapshots[a],[pair for batch,_ in raw[a+1:b] for pair in batch],protected[a])
        blocks,cost=distribute(runs,b-a-1)
        for t,payload in enumerate(blocks,a+1):schedule(t,payload,0)
        r=bytearray(frames[b])
        r[5]&=~8
        frames[b]=bytes(r)
        report['duels'].append([a,b,cost,sum(len(d) for _,d in runs)])
    for a,b in CUTS:
        pieces=[(addr+j,data[j:j+64]) for runs,_ in raw[a:b] for addr,data in runs for j in range(0,len(data),64)]
        n=(len(pieces)+28)//29
        assert n<=b-a
        start=0 if not a else b-n
        for t in range(a,b):
            if start<=t<start+n:
                schedule(t,hidden(pieces,t-start),4 if t==start else 2)
            else:
                assert rows[t][4]==255 or 378<=t<384,(t,rows[t][:6])
                frames[t]=bytes([6,0,0,0,255,0])
        assert not pieces
        if not a:
            # Give the opening full-body cel the five previously unused black fields.
            frames[n],frames[b]=frames[b],bytes([6,0,0,0,255,0])
        report['cuts'].append([a,b,start,start+n])
    banks.append(bytearray(1024))
    resume=first+len(banks)-1
    for frame in frames:
        assert len(frame)==frame[0]
        store(frame)
    header=(P/'out/diagnostics/fighters_select_r2/mundos_native_data.h').read_text()
    assert '#define NATIVE_DRAW_RESUME_BANK 157u' in header
    header=header.replace('NATIVE_DRAW_RESUME_BANK 157u',f'NATIVE_DRAW_RESUME_BANK {resume}u')
    (out/'mundos_native_data.h').write_text(header+'#define NATIVE_BRIDGES 1\n')
    report['resume']=resume
    (out/'cortes.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
    return b''.join(b.ljust(BANK,b'\x00') for b in banks)
