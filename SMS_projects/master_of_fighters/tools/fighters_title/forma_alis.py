"""Reindex existing Alis R8 packets for the Palma arena. Preserve slots and collision data."""
import json
from hashlib import sha256
from pathlib import Path
from collections import Counter
from make_duel_scene02_assets import c_values, planar
from pack_scene02_repertoire import frame_packet, verify_packet
from revise_scene02_alis import raster

P = Path(__file__).resolve().parents[2]
D = P/'out/diagnostics'
OUT = D/'alis_forma'
BASE = D/'alis_combate_r8_v2/fighters/repertoire-pages.json'
BANK = D/'hayato_versus_h1b/mirror-banks.bin'
HEADER = D/'hayato_repertoire_full_h5/duel_mirror_assets.h'
MODEL = P/'data/source_art/concept_art/alis_landale/alis_concept_sheet_v4.png'
# Start of crown, last column of rear locks, number of redundant samples.
# Excludes face, shield, and blade. The two extended kicks lean further back.
LOCKS = {9:(103,-2,2),10:(111,-4,2),11:(112,-4,2),16:(93,-5,2),
         **{i:(111,-4,2) for i in range(30,42)},
         31:(111,-5,2),34:(109,-5,2),36:(110,-4,2),37:(109,-9,2),
         38:(110,-4,2),40:(111,-11,2),63:(100,-4,2),64:(106,-3,2),
         66:(104,-4,2),67:(96,-4,3),70:(102,-3,2)}
COSTUME = {39:24,59:44}
# Only the reviewed shadow/highlight pairs. Preserve the outlines, pupil,
# fine gold piping and specular glints at boundaries between materials.
CLEAN = {(1,6),(6,1),(1,22),(6,22),(27,22),(37,21),(42,21),(63,42),(63,22)}
CROSS = ((0,1),(0,-1),(1,0),(-1,0))


def pieces(mask):
    left=set(mask)
    while left:
        visit=[left.pop()]
        part=set(visit)
        for x,y in visit:
            for u in range(x-1,x+2):
                for v in range(y-1,y+2):
                    if (u,v) in left:
                        left.remove((u,v))
                        visit.append((u,v))
                        part.add((u,v))
        yield part


def refine(art, pose):
    out = art.copy()
    if pose in LOCKS:
        top, end, trim = LOCKS[pose]
        for y in range(top, top+16):
            # Only compact a run terminating inside an existing hair mass.
            if not all(art.get((end-j,y)) in (1,6,11) for j in range(trim+1)):
                continue
            x=end
            while art.get((x,y)) in (1,6,11,22):
                x-=1
            if end-x < trim+3:
                continue
            for u in range(x+1,end+1):
                if u<=x+trim:
                    del out[u,y]
                else:
                    out[u,y]=art[u-trim,y]
    if len(out)!=len(art):
        for piece in list(pieces(out)):
            if len(piece)<=14 and all(out[k] in (1,6,11,22) for k in piece):
                for k in piece:
                    del out[k]
        assert len(list(pieces(out)))<=len(list(pieces(art))),pose
    # Restrict cleanup to the same authored surface. No fill outside the mask.
    source=out.copy()
    crown=min(y for x,y in source)
    for (x,y),v in source.items():
        adjacent=[source.get((x+i,y+j)) for i,j in CROSS]
        if y<crown+13 and v in (0,27,63,56,37,11,21,42):
            continue
        if v in (1,6,22,21,42,27,11) and v not in adjacent:
            ink,n=Counter(adjacent).most_common(1)[0]
            if n>=3 and (ink,v) in CLEAN:
                out[x,y]=ink
        if v==21 and adjacent.count(37)>=1 and None not in adjacent:
            out[x,y]=37
        if v==22 and adjacent.count(1)+adjacent.count(6)>=3:
            out[x,y]=6
    # Reference v4: cool breastplate, steel shoulder and rose shield.
    # Color selectors act only on existing ink, in pelvis-local coordinates.
    if pose in (0,1,2,3,4,5,6,7,8,18,19,20,21,22,23):
        for (x,y),v in source.items():
            if not 12<=y-crown<=19:
                continue
            if -2<=x<=4 and v in (21,22,6):
                out[x,y]=37
            elif -7<=x<-2 and v in (21,22):
                out[x,y]=42
    # Register the two-by-two eye swatch from the existing standing pose.
    eye={9:(4,111),10:(2,119),11:(2,119),86:(3,101),87:(3,103),88:(1,100),89:(1,101)}.get(pose)
    if eye:
        for dx in (0,1):
            for dy in (-1,0):
                point=eye[0]+dx,eye[1]+dy
                assert point in out
                out[point]=idle_eye[dx,dy]
    return out


def mirrored(frame):
    return [[-left-8,top,pattern] for left,top,pattern in frame['sprite_cells']]


idle_eye={}

def prepare():
    plan=json.loads(BASE.read_bytes())
    palette=plan['palette']
    header=HEADER.read_text()
    assert palette==c_values(header,'mof_duel_sprite_palette')
    bg=c_values(header,'mof_duel_bg_palette')
    raw=bytes(c_values(header,'mof_duel_bg_stage'))
    stage=[raw[i*32:i*32+32] for i in c_values(header,'mof_duel_bg_rows')]
    data=bytearray(BANK.read_bytes())
    original=bytes(data)
    rows=plan['frames']
    idle=raster(rows[1],palette)
    idle_eye.update({(dx,dy):idle[4+dx,99+dy] for dx in (0,1) for dy in (-1,0)})
    assert len(rows)==392
    stats=[]
    for pose in range(98):
        right=rows[2*pose+1]
        initial=raster(right,palette)
        target=refine(initial,pose)
        if OUT.name=="alis_gesto":
            from gesto_alis import finish
            target=finish(target,pose,idle)
        # Resolve a pixel once, even if different orientations use different
        # planes. Both costumes get a fresh copy of that resolution.
        for x,y,c in right['background_pixels']:
            target[x,y]=c
        if pose not in (21,22):
            for x,y,c in rows[2*pose]['background_pixels']:
                point=(-x-1,y)
                if target[point]!=c:
                    if 16 in (target[point],c):
                        target[point]=0
                    else:
                        target[point]=c
        if pose in (69,97):
            for k,v in target.items():
                if v==16:
                    target[k]=0
        for index in (2*pose,2*pose+1,196+2*pose,197+2*pose):
            f=rows[index]
            assert f['name']==right['name'] and f['right']==bool(index%2)
            old=frame_packet(f,bg,stage,True)
            start=(f['bank']-2)*16384+f['address']-32768
            assert data[start:start+len(old)]==old,(pose,index)
            if not f['right'] and pose in (0,18,19,20,21,22,23):
                f['sprite_cells']=mirrored(right)
            art=target.copy()
            if not f['right']:
                art={(-x-1,y):v for (x,y),v in target.items()}
                if pose in (21,22):
                    f['background_pixels']=[[-x-1,y,c] for x,y,c in right['background_pixels']]
            if f['player']:
                art={k:COSTUME.get(c,c) for k,c in art.items()}
            f['background_pixels']=[[x,y,art[x,y]] for x,y,c in f['background_pixels']]
            sprites=art.copy()
            for x,y,c in f['background_pixels']:
                del sprites[x,y]
            cells=[]
            for left,top,_ in f['sprite_cells']:
                tile=[sprites.pop((left+i%8,top+i//8),None) for i in range(64)]
                cells.append([left,top,planar([palette.index(v,1) if v is not None else 0 for v in tile]).hex()])
            assert not sprites,(index,sprites)
            f['sprite_cells']=cells
            assert raster(f,palette)==art
            packet=frame_packet(f,bg,stage,True)
            verify_packet(packet,f,bg,stage,True)
            assert len(packet)==len(old)
            assert len(cells)<=32 and max(Counter(y for _,t,_ in cells for y in range(t,t+8)).values())<=4
            data[start:start+len(old)]=packet
        back,front,echo_back,echo_front=[raster(rows[j+pose*2],palette) for j in (0,1,196,197)]
        assert back=={(-x-1,y):v for (x,y),v in front.items()},pose
        for p1,p2 in ((back,echo_back),(front,echo_front)):
            assert {k:COSTUME.get(v,v) for k,v in p1.items()}==p2,pose
        stats.append([right['name'],len(initial),len(target)])
    OUT.mkdir(exist_ok=True)
    (OUT/'mirror-banks.bin').write_bytes(data)
    for entry in plan['banks']:
        offset=(entry['bank']-2)*16384
        entry['sha256']=sha256(data[offset:offset+16384]).hexdigest()
    (OUT/'repertoire-pages.json').write_text(json.dumps(plan))
    m=json.loads((D/'fighters_select_r3/build.json').read_bytes())
    merges=m['toolchain']['makesms_extra']
    i=merges.index('out/diagnostics/hayato_versus_h1b/mirror-banks.bin:0:24:2')
    merges[i]=f'{OUT.relative_to(P)}/mirror-banks.bin:0:24:2'
    (OUT/'build.json').write_text(json.dumps(m,indent=2)+'\n')
    sources=[BASE,BANK,HEADER,MODEL,Path(__file__).resolve()]
    if OUT.name=='alis_gesto':
        sources.append(Path(__file__).resolve().with_name('gesto_alis.py'))
    (OUT/'origem.json').write_text(json.dumps(dict(sources={str(f.relative_to(P)):sha256(f.read_bytes()).hexdigest()
        for f in sources},pack=sha256(data).hexdigest(),poses=stats),indent=2))
    print(sum(a!=b for a,b in zip(original,data)), 'updated bytes')


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--gesto']:
        OUT=D/'alis_gesto'
    prepare()
