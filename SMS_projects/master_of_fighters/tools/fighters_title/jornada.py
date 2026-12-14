"""Bake native encounter plates and per-field map commands for the selected pair."""
import json
import sys

from pathlib import Path
from struct import pack
from collections import Counter
import numpy as np
from PIL import Image,ImageOps
from pack import P,BANK,carray,digest,decode,planar
from escolha import text,HUD,OUT as SELECT
from alis_lettering import lettering,ROWS
from tema import command
import encontro as e
import mundos_cels as art
import pack_mundos_cels as native

OUT=P/'out/diagnostics/fighters_journey'
OUT.mkdir(exist_ok=True)
ROWS[':']='00040000040000'
LAST_MEDIA=161
WORLD='PHANTASY STAR'
BASE=P/'out/candidates/select_02/rom/master_of_fighters.sms'
base=BASE.read_bytes()
assert digest(base)=='8f0561c1eb6a266d1a1d12688510f44a1d9f1ae4b949d05bacf6b9c19c44d13c'
arena=base[38*BANK:39*BANK]
portpal=arena[5248:5264]
print('Port palette',list(portpal))
metrics={}
pages=[bytearray(1024)]
def location():
    return LAST_MEDIA+len(pages),len(pages[-1])

def soundtrack(data,start,count):
    events,length=decode(data)
    assert start+count<=length
    state={}
    music=[[] for _ in range(count)]
    for t,k,c,v in events:
        if t<start: state[k,c]=v
        elif t<start+count: music[t-start]+=command(k,c,v)
    music[0]=sum((command(k,c,v) for (k,c),v in state.items()),[])+music[0]
    return music

def field(scene,scroll=0,pal=b'',runs=(),fx=(),hidden=False,audio=()):
    # Expose one packet at a time through the lower mapper window.
    assert len(pal) in (0,32) and len(fx)<=64 and len(audio)<64
    peak=max(Counter(row for _,y,_ in fx for row in range(y,y+8)).values(),default=0)
    assert peak<=8
    if not hidden and scene==11:
        sat=bytes(y-1 for x,y,k in fx)+b'\xd0'
        runs=list(runs)+[(0x3f00,sat)]
        if fx:runs.append((0x3f80,bytes(v for x,y,k in fx for v in (x,k))))
    total=sum(len(b) for a,b in runs)+len(pal)
    assert total<=(1800 if hidden else 360),(scene,total)
    key='shutter' if hidden else str(scene)
    metrics[key]=max(metrics.get(key,0),total)
    metrics['peak']=max(metrics.get('peak',0),peak)
    header=bytes([scene,scroll,int(hidden)*2+bool(pal),len(audio)])
    body=bytes(audio)+pal+bytes([len(runs)])+b''.join(pack('<HH',addr,len(b))+b for addr,b in runs)
    if len(pages[-1])+len(header)+len(body)>BANK:
        pages[-1].extend(bytes(BANK-len(pages[-1])))
        pages.append(bytearray(1024))
    pages[-1]+=header+body

def bulk(scene,data,pnt,beats,interval):
    chunks=[(i,data[i:i+1792]) for i in range(0,len(data),1792)]
    chunks.extend([(0x3800,pnt),(0x3f00,b'\xd0')])
    assert len(chunks)<=interval,(scene,len(chunks))
    for t in range(interval):
        field(scene,hidden=True,runs=chunks[t:t+1],audio=beats[t])

def patches(before,after):
    # Join short gaps on a row, never write a partial PNT entry.
    changed=np.flatnonzero(before!=after)
    if not len(changed):return []
    return [(0x3800+2*row[0],after[row[0]:row[-1]+1].astype('<u2').tobytes())
            for row in np.split(changed,np.where(np.diff(changed)>4)[0]+1)]

def resolve(actor,right):
    pose=art.portrait(actor)
    eye=e.EYES[actor]
    if (actor=='alis')==right:
        x,y,u,v=eye
        eye=(pose.width-u,y,pose.width-x,v)
        pose=ImageOps.mirror(pose)
    return pose,eye,e.PAIR_P0 if actor=='alis' else e.PAIR_P1

def solo(actor,right,echo):
    slot='hayato' if right else 'alis'
    img,_,_=resolve(actor,right)
    closed=art.blink(actor,art.portrait(actor))
    if (actor=='alis')==right:closed=ImageOps.mirror(closed)
    bg=e.solo_plate('eco' if echo else actor)
    ghost=e.silhouette(img)
    pal=e.solo_palette(img)
    x,y=128-img.width//2,138-img.height
    for t,gap,light,pose in e.ENTRANCE:
        layers=[]
        if actor=='hayato' and pose=='silhouette':gap=8
        if gap:layers.append(('sombra',ghost,(x+(-gap if right else gap),y+1)))
        if pose!='silhouette':layers.append((actor,closed if pose=='blink' else img,(x,y)))
        lighting=e.solo_light(slot,light,pal)
        if echo and light>=3:lighting.update({39:44,37:36,35:32,6:21})
        yield t,art.Exposure(t,slot,bg,layers,pal,(0,16,42,47,63),lighting=lighting)

def meeting(first):
    a,box,p0=resolve(first,False)
    b,box2,p1=resolve('alis',True)
    left,right=e.versus_portraits(a,b)
    names=(first,'eco' if first=='alis' else 'alis')
    bg=e.versus_plate(pair=names).copy()
    # The rail ends at line 167. Leave the P2 name above it untouched.
    lettering(bg,'MUNDO : '+WORLD,128,174,63)
    ribbons=[e.ribbon('alis',a,box),e.ribbon('hayato',b,box2)]
    cues=[(671,112,11),(682,112,63),(686,112,35)]
    cues.extend((t,gap,light) for (t,gap),light in zip(e.RIBBON_TRACK,
                (11,60,47,35,60,42,35,60,47,63),strict=True))
    cues.extend([(733,0,60),(741,0,35),(749,0,56),(756,0,35),(767,0,63),(773,0,60)])
    for tick,gap,light in cues:
        actors=[('p1',left,e.P1_ACTOR),('p2',right,e.P2_ACTOR)]
        for name,r in zip(e.RIBBON_BOX,ribbons):
            band=e.moving_ribbon(name,r,gap)
            if band:actors.append(band)
        base=bg.copy()
        if tick>=682:
            text(base,'VS',104,84,47,21,47,0)
        yield tick-671,art.Exposure(tick,'encontro',base,actors,p0,p1,('p2','olhar-hayato'),lighting={18:light})

def plate(scene,cels,length,beats,delay,echo=False):
    atlas={}
    patterns=bytearray(native.fx_patterns() if scene==11 else b'')
    states={}
    for t,cel in cels:
        tiles,pal,preview,_=native.encode(cel)
        words=[]
        for tile,flags in tiles:
            if tile not in atlas:
                atlas[tile]=len(patterns)//32
                patterns+=tile
            words.append(atlas[tile]|flags)
        if echo:
            pal=pal[:16]+bytes({39:44,37:36,35:32,6:21}.get(k,k) for k in pal[16:])
        states[t]=np.array(words,dtype='<u2'),pal
    print('Plate',scene,len(patterns)//32,flush=True)
    assert len(patterns)<=448*32
    last,old=states[0][0],None
    bulk(scene,patterns,last.tobytes(),beats,delay)
    for i in range(delay,length):
        age=i-delay
        current,pal=states[max(t for t in states if t<=age)]
        if age==16 and scene!=11:
            current=last.copy()
            current[:320]=states[17][0][:320]
        runs=patches(last,current)
        scroll=0
        if scene!=11:
            scroll=round(48*(max(0,26-age)/26)**2)*(-1 if scene==9 else 1)
        sparks=e.friction(671+age) if scene==11 else ()
        field(scene,scroll&255,pal if pal!=old else b'',runs,sparks,audio=beats[i])
        last,old=current,pal

def duel(actor,beats):
    start=location()
    plate(9,solo(actor,False,False),60,beats,10)
    plate(10,solo('alis',True,actor=='alis'),60,beats[60:],10)
    plate(11,meeting(actor),138,beats[120:],11,actor=='alis')
    return start


def patterns(image):
    a=np.asarray(image)
    return [bytes(planar(a[y:y+8,x:x+8].ravel().tolist()))
            for y in range(0,image.height,8) for x in range(0,image.width,8)]

def stage(beats):
    # Reuse the map and 6-bit palette of the actual fighting arena, including
    # patterns kept in the spare slots between streamed sprite poses.
    lookup={}
    mapping=np.frombuffer(arena[3200:4736],dtype='<u2').copy().reshape(24,32)
    mapping[:3]=mapping[3]
    mapping[5,24:29]=368
    mapping[6,25]=368
    def store(tile):
        return lookup.setdefault(tile,len(lookup))
    black=store(bytes(planar([1]*64)))
    for y,x in np.ndindex(mapping.shape):
        index=int(mapping[y,x])&511
        if index>=332:
            tile=(index-332)*32
            data=arena[tile:tile+32]
        elif index>=256:
            tile=0x25d1+(index-256)*32
            data=base[tile:tile+32]
        else:
            assert index%32>=30
            tile=4736+(index//32*2+index%32-30)*32
            data=arena[tile:tile+32]
        assert len(data)==32
        mapping[y,x]=(mapping[y,x]&0x600)|store(data)
    title=Image.new('L',(160,16),0)
    text(title,WORLD,1,1,157,13,4,3)
    ghost=title.point(lambda k: 5 if k==4 else 1 if k else 0)
    stamps=[]
    for sign in (ghost,title):
        stamps.append(np.array([store(tile)|2048 for tile in patterns(sign)],dtype='<u2').reshape(2,20))
    # Track a single moving seam under the VDP's blank leftmost column.
    prev=np.full((24,32),black,dtype='<u2')
    start=location()
    bulk(12,b''.join(lookup),prev.tobytes(),beats,8)
    for t in range(184):
        span=min(7,t//3)
        if t>=131:span=min(12,7+(t-131)//4)
        offset=48-min(48,max(0,(t-55)//2))
        screen=np.full_like(mapping,black)
        live=mapping.copy()
        if offset:
            n=(offset+7)//8
            for x in range(32-n,32):live[:,x]=mapping[:,0]
        screen[12-span:12+span]=live[12-span:12+span]
        if 20<=t<129:
            # The blue silhouette precedes the gold face, then both travel
            # with the horizon until the second opening.
            age=t-20
            for layer,lag in enumerate((0,8)):
                if age<lag:continue
                ahead=max(0,27-age+lag)
                x=11+round(20*ahead*ahead/729)
                stop=min(31,x+20)
                for col in range(x,stop):
                    screen[20:22,col-6]=stamps[layer][:,col-x]
        runs=patches(prev.ravel(),screen.ravel())
        field(12,offset,portpal+bytes(HUD) if not t else b'',runs,audio=beats[t+8])
        prev=screen
    return start

def calls():
    # Sixteen patterns in the same 432..447 window that carries the HUD banners.
    output=bytearray()
    for index,label in enumerate(('POR PALMA!','EM GUARDA!','PROVE!','VAMOS LA!',
                                  'ROUND 1','ROUND 2','ROUND 3','3','2','1','LUTA!')):
        image=Image.new('L',(64,16),0)
        if index<4:
            name=('ALIS','HAYATO','ECO','ALIS')[index]
            lettering(image,name,2,0,7)
            lettering(image,label,2,9,11)
        else:
            from alis_lettering import display_word,STROKES
            STROKES.setdefault('L',('1,0 1,14 9,14',10))
            letters=display_word(label,14 if index>=7 else 13,(11,6,1),slant=2)
            if letters.width>64:letters=letters.resize((64,letters.height),Image.Resampling.NEAREST)
            image.paste(letters.getchannel('L'),((64-letters.width)//2,(16-letters.height)//2),
                        letters.getchannel('A'))
        output+=b''.join(patterns(image))
    return output

def make():
    song=P/'out/diagnostics/jj_piloto_atuacao_r17/jj_piloto_atuacao_psg.psg'
    score=soundtrack(song.read_bytes(),548,258)
    a=duel('alis',score)
    h=duel('hayato',score)
    port=stage(soundtrack((P/'out/diagnostics/fighters_title/pulso.psg').read_bytes(),0,192))
    data=b''.join(page.ljust(BANK,b'\x00') for page in pages)
    print('Pages',len(pages),a,h,port,metrics)
    assert len(pages)+LAST_MEDIA<256
    (OUT/'timeline.bin').write_bytes(data)
    header=''.join(f'#define J_{tag}_BANK {bank}u\n#define J_{tag}_START {offset}u\n'
                   for tag,(bank,offset) in zip(('ALIS','HAYATO','PORT'),(a,h,port)))
    from tema import encode
    calls_score=soundtrack((P/'out/diagnostics/fighters_title/pulso.psg').read_bytes(),192,300)
    header+=carray('call_music',encode(calls_score)+b'\x00')
    # The old port reserves exactly three tiles at either end of the HUD.
    # The compact 3x6 capitals fit the six-letter name in the same 24 pixels.
    compact={'H':(5,5,7,5,5,5),'A':(2,5,5,7,5,5),'Y':(5,5,5,2,2,2),
             'T':(7,2,2,2,2,2),'O':(2,5,5,5,5,2)}
    name=Image.new('L',(24,8),1)
    for i,ch in enumerate('HAYATO'):
        for y,bits in enumerate(compact[ch]):
            for x in range(3):
                if bits&(4>>x):name.putpixel((4*i+x,1+y),11)
    labels=b''.join(patterns(name))+arena[32:128]
    header+=carray('hayato_alis',labels)
    header+=carray('call_tiles',calls())
    header+=carray('sky_row',arena[3200+4*64:3200+6*64])
    (OUT/'journey.h').write_text(header)
    manifest=json.loads((SELECT/'build.json').read_text())
    tc=manifest['toolchain']
    rel=OUT.relative_to(P).as_posix()
    tc['include_dirs'].insert(0,rel)
    tc['defines']['MOF_ALIS_MATCHUP']=2
    old='out/diagnostics/alis_combate_r8_v2/matchup/matchup.bin:0:2:60'
    (OUT/'battle.bin').write_bytes(base[61*BANK:62*BANK])
    tc['makesms_extra'][tc['makesms_extra'].index(old)]=rel+'/battle.bin:0:1:61'
    tc['mapper_code_banks']['SMSBANK_JOURNEY']=60
    # makesms accepts eight merges. Keep the approved opening byte-identical
    # and append the new slot-0 timeline to that transfer.
    opening=(SELECT/'opening-ui.bin').read_bytes()
    assert opening==base[109*BANK:161*BANK]
    joined=opening+bytes(BANK)+data
    (OUT/'opening-journey.bin').write_bytes(joined)
    tc['makesms_extra'][-1]=rel+f'/opening-journey.bin:0:{len(joined)//BANK}:109'
    (OUT/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    receipt=dict(metrics=metrics,p2='Alis / Eco',world=WORLD,sha256=digest(data),
        sources={str(f.relative_to(P)):digest(f.read_bytes()) for f in
                 (BASE,art.ALIS_PORTRAIT,art.HAYATO_PORTRAIT,song,P/'out/diagnostics/fighters_title/pulso.psg')})
    (OUT/'origem.json').write_text(json.dumps(receipt,indent=2)+'\n')
def verify(cart):
    # A successful makesms exit does not imply that every merge was applied.
    raw=cart.read_bytes()
    record=json.loads((OUT/'origem.json').read_text())
    for ref,sha in record['sources'].items():
        assert digest((P/ref).read_bytes())==sha,ref
    assert raw[61*BANK:62*BANK]==base[61*BANK:62*BANK]
    assert raw[109*BANK:161*BANK]==base[109*BANK:161*BANK]
    data=(OUT/'timeline.bin').read_bytes()
    offset=(LAST_MEDIA+1)*BANK
    assert digest(data)==record['sha256']
    assert raw[offset:offset+len(data)]==data,'Journey payload missing or truncated'
    print(digest(raw),len(data)//BANK,'journey banks, opening and battle music verified')

if __name__=='__main__':
    if len(sys.argv)>1:verify(Path(sys.argv[1]))
    else:make()
