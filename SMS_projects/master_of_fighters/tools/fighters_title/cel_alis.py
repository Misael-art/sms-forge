"""Convert the three illustrated Alis sheets to the existing 8x8 mirror packet ABI."""
from hashlib import sha256
from pathlib import Path
import struct
import json
import re
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import label,find_objects
from forma_alis import D,P,HEADER,MODEL,COSTUME,pieces,c_values,frame_packet,verify_packet,raster
from plan_scene02_repertoire import make_plan
from stage_alis_postures import rgb

OUT=D/'alis_cel'
BASE=D/'alis_gesto/repertoire-pages.json'
SHEETS=[OUT/'actions.png',OUT/'motion.png',OUT/'throws.png']
# Hand registration: atlas cell, pelvis relative to crop, native height,
# forward displacement and sole lift. No new paint is introduced by the packer.
KEYS=[
(0,134,53,0,0),
(16,123,52,0,0),(17,117,51,0,0),(18,123,53,0,0),(19,95,50,0,0),
(18,123,52,0,0),(19,95,50,-1,0),(16,123,53,0,0),(17,117,51,-1,0),
(28,92,42,0,0),(4,111,37,0,0),(5,83,36,0,0),(3,91,48,0,0),
(20,126,49,0,0),(21,86,39,0,4),(20,126,48,-1,0),(22,128,43,-1,2),(21,86,40,1,2),
(8,113,49,-1,0),(9,113,48,4,0),(33,90,50,0,0),
(8,113,48,-3,0),(10,129,46,6,0),(11,121,49,2,0),
(12,81,53,-1,0),(13,92,51,-2,0),(12,81,52,-2,0),
(12,81,52,-3,0),(14,94,53,-1,0),(12,81,53,-2,0),
(4,111,37,-1,0),(5,83,36,4,0),(4,111,37,1,0),
(4,111,37,-2,0),(7,87,47,2,0),(28,92,41,0,0),
(28,92,40,-1,0),(6,127,36,1,0),(4,111,37,0,0),
(4,111,36,-2,0),(42,126,42,3,0),(28,92,39,1,0),
(20,126,48,0,0),(22,128,43,2,3),(21,86,39,1,2),
(20,126,47,-1,0),(23,123,43,1,0),(21,86,40,1,2),
(21,86,40,0,2),(15,117,38,0,4),(20,126,48,1,0),
(21,86,40,-1,2),(15,117,39,1,0),(20,126,47,0,0),
(8,113,47,-2,0),(9,113,48,6,0),(11,121,48,2,0),
(32,111,49,1,0),(33,90,51,-1,0),(34,87,50,-1,0),(35,105,49,2,0),(33,90,50,0,0),
(24,112,49,-1,0),(25,99,44,-2,0),(5,83,35,-1,0),
(3,91,47,-2,0),(5,83,36,-1,0),(21,86,39,-1,2),
(26,121,42,0,2),(27,151,19,0,0),(28,92,42,0,0),
(36,84,54,0,0),(37,95,44,0,0),(38,123,44,0,1),(39,116,35,0,0),(26,121,41,-1,0),(43,105,30,0,0),
(29,100,53,0,0),(29,100,52,0,0),(29,100,53,1,0),
(29,100,53,0,0),(25,99,46,0,0),(29,100,52,0,0),
(40,90,52,0,0),(10,129,47,4,0),(0,134,52,0,0),
(44,115,52,0,0),(45,115,53,0,0),(46,115,54,0,0),(47,115,52,0,0),
(41,90,48,-2,0),(8,113,48,0,0),(10,129,46,3,0),(40,90,51,0,0),
(31,138,46,0,0),(11,121,49,0,0),(30,90,62,0,0),(31,138,47,2,0)]
assert len(KEYS)==98

# Match the artist's material swatches before mapping to SMS 6-bit ink.
SWATCHES={0:[(6,2,7),(39,17,23)],1:[(93,20,8),(106,41,16)],
    6:[(198,86,12),(164,64,0)],11:[(249,181,24),(255,236,42)],
    37:[(58,55,138),(91,90,168)],39:[(244,71,131),(212,58,105)],
    21:[(101,95,108)],22:[(174,128,100)],27:[(255,195,149),(249,156,99)],
    59:[(255,147,195)],42:[(177,174,182)],56:[(36,198,245),(0,132,215)],
    63:[(255,251,209),(253,254,254),(248,232,181)]}


def cuts(file):
    im=np.array(Image.open(file).convert('RGB'),dtype=np.int32)
    r,g,b=im.transpose(2,0,1)
    mask=(g<150)|(g<r+55)|(g<b+50)
    labels,_=label(mask)
    rect=[(y,x,i) for i,(y,x) in enumerate(find_objects(labels),1) if y.stop-y.start>60]
    assert len(rect)==16
    for y,x,i in sorted(rect,key=lambda v:(v[0].start//300,v[1].start)):
        tile=im[y,x].copy()
        tile[labels[y,x]!=i]=[0,255,0]
        yield tile


def sample(tile,w,h):
    # Majority material in the central footprint; preserve antialiased ink
    # only as samples of its named material. Chroma key never enters CRAM.
    a,b=tile.shape[:2]
    inks=[(k,c) for k,colors in SWATCHES.items() for c in colors]+[(-1,(0,255,0))]
    codes=np.array([k for k,_ in inks])
    colors=np.array([c for _,c in inks],dtype=np.int32)
    score=np.zeros((h,w,65),dtype=np.int32)
    for j in (.23,.5,.77):
        for i in (.23,.5,.77):
            v=tile[np.ix_(((np.arange(h)+j)*a/h).astype(int),((np.arange(w)+i)*b/w).astype(int))]
            ink=codes[((v[:,:,None]-colors)**2).sum(axis=3).argmin(axis=2)]
            score[np.arange(h)[:,None],np.arange(w),ink]+=int(1+2*(j==.5 and i==.5))
    pixels=score.argmax(axis=2)
    art={(x,y):int(pixels[y,x]) for y,x in zip(*np.where(pixels!=64))}
    return max(pieces(art),key=len),art


def artwork():
    atlas=[x for file in SHEETS for x in cuts(file)]
    data=json.loads(BASE.read_bytes())
    pal=data['palette']
    bg=c_values(HEADER.read_text(),'mof_duel_bg_palette')
    @lru_cache(None)
    def project(cell,w,h):
        mask,colors=sample(atlas[cell],w,h)
        art={(int(x),int(y)):colors[x,y] for x,y in mask}
        return art
    for i,spec in enumerate(KEYS):
        k,u,h,shift,lift=spec
        wide=i in (22,25,28,37,40,69,76,84,92)
        w={22:59,25:42,28:43,37:41,40:46,69:51,76:43}.get(i,round(atlas[k].shape[1]*.18))
        for width in range(w,23,-1):
            art={(x-round(u*width/atlas[k].shape[1])+shift,y+144-h-lift):v
                 for (x,y),v in project(k,width,h).items()}
            if max(x for x,y in art)>42:continue
            plan=make_plan(art,pal,bg if wide else (),max_objects=32)
            if plan and (not wide or max(map(len,plan[2]))<=(7 if i in (22,84,92,69) else 4)):
                break
        else: raise ValueError((i,w))
        print(i,k,width,h,len(plan[0]),len(plan[1]),len(art))
        yield art



def pack(views):
    src=json.loads(BASE.read_bytes())
    pal=src['palette']
    header=HEADER.read_text()
    bg=c_values(header,'mof_duel_bg_palette')
    raw=bytes(c_values(header,'mof_duel_bg_stage'))
    stage=[raw[i*32:i*32+32] for i in c_values(header,'mof_duel_bg_rows')]
    # Leave the Hayato packets at the tails of the original banks untouched.
    data=bytearray((BASE.parent/'mirror-banks.bin').read_bytes())
    before=bytes(data)
    entries=header.split('mirror_frames[252] = {\n')[1].split('};')[0].splitlines()
    limits=[16384]*12
    for entry in entries[196:]:
        addr,bank,*_=re.findall(r'0x[0-9A-F]+|[0-9]+',entry)
        bank=int(bank)
        if bank<26:
            j=(bank-2)%12
            limits[j]=min(limits[j],int(addr,16)-32768)
    used=[252*5]+[0]*11
    packets={}
    for pose,art in enumerate(views):
        cells,spill,phases=make_plan(art,pal,bg,max_objects=32)
        assert not set(COSTUME).intersection(spill.values())
        assert max(map(len,phases))<=7 and len(cells)<=32
        assert min(x for x,y in art)>=-43 and max(x for x,y in art)<=42
        for right in (False,True):
            key=2*pose+int(right)
            for owner in (0,1):
                f=src['frames'][key+196*owner]
                def pos(x): return x if right else -1-x
                def color(v): return COSTUME.get(v,v) if owner else v
                pixels={(pos(x),y):color(v) for (x,y),v in art.items()}
                rest={(pos(x),y):v for (x,y),v in spill.items()}
                objects=[]
                for left,top,_ in cells:
                    left=left if right else -8-left
                    tile=[]
                    for j in range(64):
                        point=left+j%8,top+j//8
                        tile.append(pal.index(pixels[point],1) if point in pixels and point not in rest else 0)
                    from make_duel_scene02_assets import planar
                    objects.append([left,top,planar(tile).hex()])
                f.update(sprite_cells=objects,background_pixels=[[x,y,v] for (x,y),v in rest.items()],
                         count=len(objects),sprite_count=len(objects),
                         background_cells_by_phase=[sorted({((x+t)//8,y//8) for x,y in rest}) for t in range(8)])
                f['spill_tiles']=max(map(len,f['background_cells_by_phase']))
                assert raster(f,pal)==pixels
                payload=bytes(frame_packet(f,bg,stage,True))
                verify_packet(payload,f,bg,stage,True)
                if not owner:
                    if payload not in packets:
                        page=next(j for j in range(12) if used[j]+len(payload)<=limits[j])
                        packets[payload]=page,used[page]
                        used[page]+=len(payload)
                    page,offset=packets[payload]
                    size=len(payload)
                    entries[key]=f"{{0x{32768+offset:04X}u,{page+2}u,{len(objects)}u,{f['spill_tiles']}u}},"
                assert size==len(payload)
                f.update(bank=page+2+12*owner,address=32768+offset)
                index=(f['bank']-2)*16384+offset
                data[index:index+size]=payload
    for f in src['frames']:
        index=(f['bank']-2)*16384+f['address']-32768
        packet=frame_packet(f,bg,stage,True)
        assert data[index:index+len(packet)]==packet
    # Page 2 also carries a five-byte descriptor per key for the boot cache.
    for i,entry in enumerate(entries):
        addr,bank,count,spill=re.findall(r'0x[0-9A-F]+|[0-9]+',entry)
        struct.pack_into('<HBBB',data,i*5,int(addr,16),int(bank),int(count),int(spill))
    for i,row in enumerate(src['banks']):
        a=i*16384
        assert data[a+limits[i%12]:a+16384]==before[a+limits[i%12]:a+16384]
        row['sha256']=sha256(data[a:a+16384]).hexdigest()
    src.update(max_count=max(f['count'] for f in src['frames']),max_spill=max(f['spill_tiles'] for f in src['frames']))
    (OUT/'mirror-banks.bin').write_bytes(data)
    (OUT/'repertoire-pages.json').write_text(json.dumps(src))
    start=header.index('static const MofMirrorFrame mirror_frames[252]')
    end=header.index('};',start)+2
    (OUT/'duel_mirror_assets.h').write_text(header[:start]+
        '#define mirror_frames (*(const MofMirrorFrame (*)[252])0xd800u)'+header[end:])
    m=json.loads((BASE.parent/'build.json').read_bytes())
    tc=m['toolchain']
    tc['include_dirs'].insert(0,str(OUT.relative_to(P)))
    tc['makesms_extra']=[x.replace('alis_gesto/','alis_cel/') for x in tc['makesms_extra']]
    tc['defines']['MOF_DUEL_BANKED_GROUND']=2
    (OUT/'build.json').write_text(json.dumps(m,indent=2))
    sources=[MODEL,BASE,BASE.parent/'mirror-banks.bin',HEADER,*SHEETS,Path(__file__).resolve()]
    receipt=dict(sources={str(x.relative_to(P)):sha256(x.read_bytes()).hexdigest() for x in sources},
                 pack=sha256(data).hexdigest(),used=used,limits=limits,keys=KEYS)
    (OUT/'origem.json').write_text(json.dumps(receipt,indent=2))
    print('banks',used,limits)


if __name__=='__main__':
    views=list(artwork())
    im=Image.new('RGB',(7*76,14*68),(81,140,151))
    for i,art in enumerate(views):
        for (x,y),c in art.items():
            im.putpixel((i%7*76+31+x,i//7*68+65+y-144),rgb(c))
    im.resize((im.width*2,im.height*2),0).save(OUT/'prova.png')
    pack(views)
