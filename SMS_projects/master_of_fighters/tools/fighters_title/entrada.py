"""Build resident select UI and interruptible, field-sized transfers for slot 0."""
import json
from struct import pack
import sys
from pathlib import Path
from collections import Counter

import numpy as np
from PIL import Image
import escolha as ui
import mundo_vermelho as red
from pack import BANK, P, digest, planar, carray

OUT = P/'out/diagnostics/fighters_select_r3'
PRIOR = P/'out/diagnostics/fighters_journey'
PAGE = 170
W, H = 10, 18
ACTORS = ('alis', 'hayato')
START = 10  # badge + eight edges, followed by reusable mini and name slots
slots = []
pages = [bytearray(1024)]
pictures = [np.asarray(ui.compose(i)) for i in range(2)]
metrics = {}

class Atlas:
    def __init__(self, first):
        self.first = first
        self.tiles = []
        self.keys = {}

    def tile(self, a):
        if a.tobytes() not in self.keys:
            n = self.first + len(self.tiles)
            self.tiles.append(planar(a.tobytes()))
            for flip in range(4):
                key = a[::(-1 if flip&2 else 1), ::(-1 if flip&1 else 1)].tobytes()
                self.keys.setdefault(key, n | (flip<<9))
        return self.keys[a.tobytes()]

    def map(self, a):
        return np.array([[self.tile(a[y:y+8,x:x+8]) for x in range(0,a.shape[1],8)]
                         for y in range(0,a.shape[0],8)], dtype='<u2')

def mini(h):
    tiles, poses = [], []
    for cel in ui.minis(h):
        ids = []
        for y in range(0,40,8):
            for x in range(0,32,8):
                key = planar(cel[y:y+8,x:x+8].tobytes())
                # The top ten patterns stream in place. The feet stay resident.
                n = len(tiles)
                ids.append(START+(n if n<20 else n-20 if n<30 else n-10))
                tiles.append(key)
        poses.append(ids)
    return tiles, poses

def base():
    global blank, shell, common
    # Neutral card borders never change. The marker and the active rim are SAT.
    plane = pictures[0].copy()
    plane[56:88,88:120] = pictures[1][56:88,88:120]
    plane[16:160,:80] = 1
    plane[96:160,80:88] = 1
    plane[160:,:88] = 1
    marker = Image.new('L',(16,8),3)
    ui.lettering(marker,'1P',2,0,2)
    rim = pictures[0][56:88,88:120]
    rim = np.where((rim==3)&(rim!=plane[56:88,88:120]),3,0).astype('uint8')
    edges = []
    for y in range(4):
        for x in range(4):
            tile = planar(rim[y*8:y*8+8,x*8:x*8+8].tobytes())
            if not any(tile):
                continue
            if tile not in edges:
                edges.append(tile)
            slots.append((8*x,8*y,2+edges.index(tile)))
    assert len(edges)<=START-2
    prefix = b''.join(planar(marker.crop((x,0,x+8,8)).tobytes()) for x in (0,8))+b''.join(edges)
    common = Atlas(0)
    shell = common.map(plane)
    common.first = 448-len(common.tiles)
    shell = (shell+common.first)|2048
    blank = shell[2,0]
    data = prefix.ljust(common.first*32,b'\0')+b''.join(common.tiles)
    assert len(data)==448*32
    return (pack('<H',len(data))+bytes(ui.ALIS)+data+shell.tobytes()).ljust(BANK,b'\xff')

def actor(h):
    tiles, poses = mini(h)
    idle = tiles[:20]+tiles[30:]
    badge = Atlas(START+len(idle))
    label = pictures[h][160:,:88].copy()
    glyph = np.asarray(ui.face('HAYATO' if h else 'ALIS',58,12))!=0
    assert (label[9:21,15:73][glyph]==4).all()
    label[9:21,15:73][glyph] = 15
    tag = badge.map(label)
    tag[1,1:10] |= 2048
    tag[2:] |= 2048
    actor = Atlas(0)
    face = actor.map(pictures[h][16:160,:80])
    # The first free lock of hair can enter a formerly shared blank tile.
    y,x = (0,0) if h else (2,0)
    actor.tiles.append(actor.tiles[face[y,x]])
    face[y,x] = len(actor.tiles)-1
    shadow = Atlas(START)
    # The palette's blue is also painted on the costume. Trace the shadow
    # from the source alpha instead, with a one-pixel leading edge.
    solid = ui.artwork(h)[1][:144,:80]
    edge = solid & ~np.pad(solid[:,1:],((0,0),(0,1)))
    mask = shadow.map(np.where(edge,7,np.where(solid,0,1)).astype('uint8'))
    start = START + max(len(idle)+len(badge.tiles),len(shadow.tiles))
    face += start
    print(ACTORS[h],common.first, len(idle),len(badge.tiles),len(shadow.tiles),len(actor.tiles),start+len(actor.tiles))
    assert start+len(actor.tiles)<=common.first
    return idle+badge.tiles, poses, tag, actor, face, shadow.tiles, mask, start


def sat(h, pose=None):
    x,y = 88+32*h,56+64*h
    items = [(x-3,y-5,0),(x+5,y-5,1)]
    items += [(x+u,y+v,k) for u,v,k in slots]
    if pose is not None:
        items += [(55+(i%4)*8,125+(i//4)*8,k) for i,k in enumerate(pose)]
    peak = max(Counter(line for _,y,_ in items for line in range(y,y+8)).values())
    assert peak<=8 and len(items)<=64 and all(y!=209 for _,y,_ in items)
    metrics['peak'] = max(metrics.get('peak',0),peak)
    metrics['sprites'] = max(metrics.get('sprites',0),len(items))
    return [(0x3f00,bytes(y-1 for x,y,k in items)+b'\xd0'),
            (0x3f80,bytes(n for x,y,k in items for n in (x,k)))]

def rows(a,y=2):
    return [(0x3800+64*(y+i),line.tobytes()) for i,line in enumerate(a)]

def move(a,gap,under=None):
    image = np.full_like(a,blank) if under is None else under.copy()
    image[:,:W-gap] = a[:,gap:]
    return image

def packet(runs):
    data = bytearray()
    cost = 0
    for dest,block in runs:
        assert len(block)>0 and (dest+len(block)<=0x4000 or 0xc000<=dest<dest+len(block)<=0xc020)
        for k in range(0,len(block),240):
            part = block[k:k+240]
            cost += len(part)*21+96
            data.extend(pack('<BH',len(part),0x4000|(dest+k)))
            data.extend(part)
    assert cost<=9950,cost
    metrics['max_io_cycles_estimate'] = max(cost,metrics.get('max_io_cycles_estimate',0))
    data.append(0)
    if len(pages[-1])+len(data)>BANK:
        pages.append(bytearray(1024))
    ref = pack('<BH',PAGE+len(pages),len(pages[-1]))
    pages[-1].extend(data)
    return ref

def transfer(tiles,slot):
    for k in range(0,len(tiles),12):
        yield [((slot+k)*32,b''.join(tiles[k:k+12]))]

def entry(h,assets):
    extras, poses, tag, atlas, portrait, silhouettes, mask, first = assets
    colors = ui.HAYATO if h else ui.ALIS
    # The two dimming fields can be interrupted even while the old mask occupies
    # the same slots. Only the P1 subpalette is hidden on an interrupted entry.
    clean = rows(shell[20:24,:11],20)+sat(h)+[(0xc01f,b'\x0f')]
    dim = bytes(16 if i==1 else 0 for i in range(16))
    yield packet(clean+[(0xc000,dim)])
    yield packet(clean+[(0xc000,bytes([16])*16)])
    # Use the hidden mini / name patterns for the exact two-ink contour.
    load = list(transfer(silhouettes,START))
    assert len(load)<=5
    for t in range(5):
        yield packet((load[t] if t<len(load) else [])+([(0xc000,bytes([16])*16)] if t==3 else []))
    load = list(transfer(atlas.tiles,first))
    for t in range(22):
        if t in (0,1,3,5,8,11,15):
            gap = {0:8,1:6,3:4,5:3,8:2,11:1,15:0}[t]
            shade = bytearray(dim)
            shade[7] = 52 if t<5 else 36 if t<15 else 32
            yield packet(rows(move(mask,gap))+[(0xc000,shade)])
        else:
            yield packet(load.pop(0) if load else [])
    assert not load
    # The shadow holds at the landing mark while the painted cel catches up.
    for t,gap in enumerate((8,6,4,3,2,2,1,1,1,0)):
        runs = rows(move(portrait,gap,mask)) if t not in (5,7,8) else []
        if t in (0,2,4):
            ramp = list(red.sprite_palette((8,0,12,0,16)[t]))
            palette = [ramp[red.SPRITE_INDEX.get(c,0)] if c in red.SPRITE_INDEX else c for c in colors]
            palette[1] = 16
            runs.append((0xc000,bytes(palette)))
        yield packet(runs)
    # It is now safe to overwrite the contour. Reveal the name and mini together.
    for chunk in transfer(extras,START):
        yield packet(chunk)
    yield packet(rows(tag,20)+sat(h,poses[0]))

# Free tips in the selection crop. Coordinates are relative to its own top.
# The protected face, the hand and the gold shoulder trim never follow the wind.
TIPS = (
    (
        (((0,20),(11,23),(21,20),(25,25),(19,31),(0,32)),(0,16,27,36),22,
         (0,5,6,7,8),((1,-3),(0,2))),
        (((0,34),(18,33),(24,36),(20,42),(0,48)),(0,29,26,51),21,
         (0,5,6,7,8),((0,-2),(1,2))),
        (((0,112),(20,110),(22,120),(17,132),(0,138)),(0,106,24,141),19,
         (0,5,11,12,14),((0,2),(0,-2))),
    ),(
        (((0,11),(10,13),(20,9),(26,12),(20,20),(1,24)),(0,5,28,27),22,
         (0,3,5,7),((1,-3),(0,2))),
        (((0,24),(15,22),(25,21),(23,27),(8,33),(0,33)),(0,18,26,37),23,
         (0,3,5,7),((0,-2),(1,2))),
        (((0,111),(19,114),(26,120),(22,132),(0,135)),(0,107,28,139),22,
         (0,3,5,7,8),((1,2),(0,-3))),
    ))

def gust(h,assets):
    _,poses,_,atlas,portrait,_,_,first = assets
    a = pictures[h][16:160,:80]
    art = Image.fromarray(np.where(a==1,255,a).astype('uint8'))
    cels = red.wind_frames(ACTORS[h],art,TIPS[h])
    frames = []
    for cel in cels:
        pic = np.asarray(cel).copy()
        pic[pic==255] = 1
        assert np.array_equal(a[34:83,25:],pic[34:83,25:])
        tiles = list(atlas.tiles)
        for y,x in np.ndindex(portrait.shape):
            word = int(portrait[y,x])
            tile = pic[y*8:y*8+8,x*8:x*8+8]
            data = planar(tile[::-1 if word&1024 else 1,::-1 if word&512 else 1].tobytes())
            idx = (word&511)-first
            if data!=atlas.tiles[idx]:
                assert (portrait&511==idx+first).sum()==1,(x,y)
                tiles[idx] = data
        frames.append(tiles)
    # Follow the opening's 0-1-2-1 accents twice. Fabric follows the hair.
    last = 0
    runs = {}
    for t in range(48):
        phase = red.entry_phase(ACTORS[h],t%24) if t<44 else 0
        if phase!=last:
            changed = [(i+first,b) for i,b in enumerate(frames[phase]) if b!=frames[last][i]]
            assert len(changed)>1
            for i,(index,b) in enumerate(changed):
                runs.setdefault(t+i//10,[]).append((index*32,b))
            last=phase
    assert max(runs)<48
    for t in range(48):
        changes = runs.get(t,[])
        if t in (0,7,16,23,32,39):
            changes.append((0xc01f,bytes([63 if t%16==0 else 15])))
        yield packet(changes)

def program(h):
    assets = actor(h)
    intro = list(entry(h,assets))
    tiles,poses = mini(h)
    idle = [packet([(START*32,b''.join(tiles[i:i+10])),sat(h,poses[i//20])[1]]) for i in (0,20)]
    wind = list(gust(h,assets))
    print('fields',len(intro),len(idle),len(wind))
    assert len(intro)==46
    return b''.join(intro+idle+wind)

def make():
    OUT.mkdir(exist_ok=True)
    initial = base()
    records = b''.join(program(i) for i in range(2))
    header = (ui.OUT/'fighters_ui.h').read_text().split('static const unsigned char ui_cast')[0]
    header += '#define UI_MOTION 1\n#define UI_GRID_PAGE 170u\n'
    header += carray('ui_hud',ui.HUD)+carray('ui_steps',records)
    (OUT/'fighters_ui.h').write_text(header)
    raw = initial+b''.join(b.ljust(BANK,b'\0') for b in pages)
    import cortes
    raw += cortes.build(OUT,PAGE+len(raw)//BANK)
    old = (PRIOR/'opening-journey.bin').read_bytes()
    assert len(old)==(PAGE-109)*BANK and PAGE+len(raw)//BANK<=256
    (OUT/'opening-grid.bin').write_bytes(old+raw)
    manifest = json.loads((PRIOR/'build.json').read_text())
    tc = manifest['toolchain']
    rel = OUT.relative_to(P).as_posix()
    tc['include_dirs'].insert(0,rel)
    tc['makesms_extra'][-1] = rel+f'/opening-grid.bin:0:{len(old+raw)//BANK}:109'
    (OUT/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    source = json.loads((ui.OUT/'origem.json').read_text())['source']
    for key,value in source.items():
        assert digest((P/key).read_bytes())==value
    metrics.update(source=source,opening=digest(old),select=digest(raw),
                   first=PAGE,banks=len(raw)//BANK,common=448-common.first)
    (OUT/'origem.json').write_text(json.dumps(metrics,indent=2)+'\n')

if __name__=='__main__':
    if len(sys.argv)==1:
        make()
    else:
        binary=Path(sys.argv[1]).read_bytes()
        expected=(OUT/'opening-grid.bin').read_bytes()
        assert binary[109*BANK:109*BANK+len(expected)]==expected
        assert (ui.OUT/'ponte-e-tema.psg').read_bytes() in binary[26*BANK:27*BANK]
        print('Grid, journey, title, opening and theme OK',digest(binary))
