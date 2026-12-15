"""Pack the confirmed attack and a separately callable defender clip."""
from pathlib import Path
import struct, sys, json, math
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from arte import P, OUT, SRC, HIT, attacks, film, build_cel, encode, sha256
from score import track
sys.path.insert(0,str(P.parents[1]/'tools/sms_wrapper'))
from audit_sprite_line_sim import simulate

BANK=16384
HIT_AT=350
END=420
# 34 exposures, with two extra wing phases, before entering the reaction.
ORDER=list(range(20))+[18,17]+list(range(20,32))
TIMES=[i*10+10*(i>=12) for i in range(34)]
REACTION=P/'data/source_art/scenes/impactos/alis_recuo_01.png'
HADES=REACTION.with_name('hades_recuo_01.png')
COVER=P/'out/diagnostics/guardioes_algol_proposta_20261215/guardioes.png'
CUT=P/'out/diagnostics/alis_guardioes_a/camadas/corte.png'
FONT=P/'data/source_art/type/barlow/Barlow-SemiBold.ttf'
MODEL=P/'data/source_art/concept_art/alis_landale/alis_concept_sheet_v4.png'
CAPTIONS=('MEUS AMIGOS...','POR ALGOL!')
CHARS=sorted(set(''.join(CAPTIONS))-{' '})
assert len(CHARS)<=16
def glyphs():
    font=ImageFont.truetype(str(FONT),11)
    letters=[]
    for c in CHARS:
        im=Image.new('L',(8,8))
        ImageDraw.Draw(im).text((4,8),c,font=font,fill=255,anchor='ms')
        letters.append(np.uint8(np.array(im)>86)*3)
    return encode(np.stack(letters))

def caption(n):
    label=CAPTIONS[0] if n<4 else CAPTIONS[1] if 24<=n<32 else ''
    words=[0 if c==' ' else 0x800+432+CHARS.index(c) for c in label.center(32)]
    return struct.pack('<32H',*words)+bytes(24)

def sprites():
    raw=bytearray(32)
    def add(indices):
        result=[]
        h,w=indices.shape
        for y in range(0,h,8):
            for x in range(0,w,8):
                tile=indices[y:y+8,x:x+8]
                if tile.any():
                    result.append((x,y,len(raw)//32))
                    raw.extend(encode(tile[None,:,:]))
        return result
    # Existing transparent slash, independent of the target and of the actor.
    src=np.asarray(Image.open(CUT).convert('RGBA').resize((64,64),Image.Resampling.NEAREST))
    slash=add(np.where(src[:,:,3]<128,0,1+(src[:,:,1]>85).astype(int)+(src[:,:,1]>205)))
    base=Image.open(COVER).convert('RGB')
    def light(box,size):
        im=np.asarray(base.crop(box).resize(size,Image.Resampling.LANCZOS))
        return add(np.where(im[:,:,1]<82,0,np.where(im[:,:,0]>177,3,4)))
    feather=light((674,724,795,818),(24,16))
    star=light((744,343,756,355),(8,8))
    assert len(star)==1 and 1<len(feather)<=6 and len(raw)<=34*32,(len(raw),slash,star,feather)
    return raw,slash,feather,star[0][2]

def effects(f,alt):
    objects=[]
    def put(x,y,k):
        if 9<=x<=239 and 39<=y<=145:
            objects.append((round(x),round(y),k))
    def spark(x,y):put(x,y,dot)
    def plume(x,y):
        for u,v,k in wing:put(x+u,y+v,k)
    t=f-HIT_AT
    if t>=0:
        if not alt and t<18:
            for x,y,k in slash:put(55+t*5+x,77-t*2+y,k)
        else:
            for j in range(16):
                a=j*math.pi/8
                r=(t+3-j%4)*(3.6 if alt else 2.4)
                if r>0 and (j%2==0 or t>=6):spark(123+math.cos(a)*r,88+math.sin(a)*r*.64)
            if 20<=t<61:plume(35+12*math.sin(t*.16),50+(t-20)*2)
    elif 210<=f<250:
        u=f-210
        plume(144-5*u if u<20 else 42+2*(u-20),70+int(9*math.sin(u*.2))+u)
    elif 80<=f<110:
        spark(162+int((f-80)*1.8),65)
    elif 10<=f<27:
        spark(84+f-10,95)
    elif 40<=f<70:
        spark(177+(f-40)*.98,89)
    if 70<=f<80 or 110<=f<130 or 151<=f<210 or 296<=f<350:
        x,y,age=(220,98,f-70) if f<80 else (201,71,f-110) if f<130 else (119,113,f-151) if f<210 else (61,133,f-296)
        for j in range(12):
            r=((age+j*3)%19)*4
            if f>=296:r=80-r
            spark(x+r*math.cos(j*2.4),y+r*.65*math.sin(j*2.4))
    if f<350 and not 10<=f<40:
        for j in range(7):
            x=18+(j*43-f*(1 if f<170 else 3))%212
            if x<61 or x>186:spark(x,44+(j*23)%93)
    report=simulate(dict(sprite_size='8x8',screen_h=192,sat_terminated=True,
                         sprites=[dict(x=x,y=y,tile=k) for x,y,k in objects]))
    assert len(objects)<=25 and not report['violations'],(f,report)
    peaks.append((report['peak_per_line'],len(objects),f))
    return (bytes(y-1 for x,y,k in objects).ljust(26,b'\xd0')+
            bytes(v for x,y,k in objects for v in (x,k)).ljust(50,b'\0'))

def light(f,n,inks):
    a=list(inks)
    def tint(c,steps):
        return sum(min(3,max(0,((c>>s)&3)+steps))<<s for s in (0,2,4))
    if f<3 or f>=407:
        level=3-f if f<3 else (f-407)//3
        a=[tint(c,-level) for c in a]
    elif f in (70,110,169,350,351):
        a=[tint(c,2 if f==350 else 1) if j else 0 for j,c in enumerate(a)]
        if f==350:a[1:]=[63 if c else 0 for c in a[1:]]
    elif 71<=f<80 or 111<=f<130:
        a[13:16]=[35,59,63] if f%5<2 else [19,35,59]
    elif 160<=f<169:
        a[9:12]=[11,31,63] if f%4<2 else [7,11,31]
    elif 170<=f<230:
        a[12]=[56,60,62,63][f%4]
    elif 297<=f<350:
        a[13]=[56,60,62,63][(f//2)%4]
        if f>=335:a[14]=59
    elif 352<=f<364:
        a[5:9]=[35,39,59,63] if f%5<3 else [38,42,58,63]
    # Black tile zero also frames the letterbox.
    assert a[0]==0 and max(a)<64
    return bytes(a)

def scroll(f):
    for start,end,dx in [(0,40,7),(40,70,6),(80,110,7),(130,166,-4),(170,230,12),
                         (230,250,4),(250,269,-5),(270,350,8),(370,401,10)]:
        if start<=f<end:return round(dx*((f-start)/(end-start)-.5))&255
    for hit in [70,110,350]:
        if 0<=f-hit<8:return (4,-3,3,-2,1,-1,1,0)[f-hit]&255
    return 0

def put16(x):return struct.pack('<H',x)
def stream(n,slot,part):
    """Ten 656-byte fields, with the last 984 bytes going to the hidden PNT."""
    base=34+slot*175
    pnt=[0x3800,0x3000][slot]
    raw,ix,flags,codes,_,err=part
    assert len(raw)<=174*32 and base+174<=383
    m=np.zeros((14,32),'<u2')
    m[:,2:30]=((ix+base)|flags).reshape(14,28)
    body=raw.ljust(17*328,b'\0')+m.tobytes()+caption(n)
    assert len(body)==6560
    def addr(k):
        if k<17*328:return 32*base+k
        if k<17*328+896:return pnt+320+k-17*328
        return pnt+21*64
    # Destinations include the write flag of the VDP.
    packed=bytearray()
    for i in range(10):
        for j,w in ((0,328),(328,240),(568,88)):
            k=656*i+j
            packed+=put16(0x4000|addr(k))+body[k:k+w]
    return bytes(packed)

def table(typ,name,values):
    return 'static const '+typ+' '+name+'[]={'+','.join(map(str,values))+'};\n'

def pack():
    global slash,wing,dot,peaks
    peaks=[]
    files=[MODEL,CUT,FONT,COVER,SRC/'arco.png',SRC/'asas.png',SRC/'chamado.png',REACTION,HADES]
    hashes={str(f.relative_to(P)):sha256(f.read_bytes()).hexdigest() for f in files}
    assert hashes==json.loads(Path(__file__).with_name('fontes.json').read_text())['files']
    raw,slash,wing,dot=sprites()
    # Do not use the attacker, marks or arena of the original two-person sheet.
    deck=attacks()
    # Source is 4:1. Follow the shoulders with a 2:1 camera, never squeeze.
    for im,center in zip(film(REACTION,4,1),(436,532,622,700)):
        x=center-im.height
        deck.append((im.crop((x,0,x+2*im.height,im.height)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),HIT))
    parts=[build_cel(im,pal,174) for im,pal in deck]
    for k,part in enumerate(parts):part[4].save(OUT/f'cel{k}.png')
    clips=ORDER+[32,33,34,35]
    starts=TIMES+[350,360,370,380]
    assert starts[0]==0 and min(y-x for x,y in zip(starts,starts[1:]))==10
    data=bytearray()
    def bank(content):
        assert len(content)<=BANK
        data.extend(content.ljust(BANK,b'\xff'))
        return 1+len(data)//BANK
    start=bank(raw.ljust(34*32,b'\0')+glyphs().ljust(512,b'\0'))
    header='#define ALGOL_LENGTH 420\n#define ALGOL_HIT 350\n'
    header+=table('uint8_t','algol_sprite_inks',[0,35,59,63,62]+[0]*11)
    assert start==2
    packets=[stream(n,i%2,parts[n]) for i,n in enumerate(clips)]
    for x,y in zip(packets[::2],packets[1::2]):bank(x+y)
    # Both trees use the same shot data. Only SAT, music and scroll are per attack.
    header+=table('uint16_t','algol_start',starts)
    arrangements=track(END)
    for alt in (False,True):
        records=[]
        for f in range(HIT_AT if alt else 0,END):
            i=max(i for i,v in enumerate(starts) if v<=f)
            n=clips[i]
            desc=bytes([255 if i%2==0 else 253,scroll(f)])+light(f,n,parts[n][3])
            rec=desc+effects(f,alt)+arrangements[f]
            assert len(rec)==105
            records.append(rec)
        for j in range(0,len(records),150):
            b=bank(b''.join(records[j:j+150]))
            if j==0:header+='#define ALGOL_'+('ALT' if alt else 'FX')+f' {b}\n'
    # Defender study. Same lighting, contact and timing as the other defender.
    hs=[]
    for k,(im,center) in enumerate(zip(film(HADES,4,1),(397,483,577,717))):
        x=center-im.height
        view=im.crop((x,0,x+2*im.height,im.height)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        part=build_cel(view,HIT,174)
        part[4].save(OUT/f'hades{k}.png')
        hs.append(part)
    for i in (0,2):
        z=bank(stream(32+i,0,hs[i])+stream(33+i,1,hs[i+1]))
        if not i:header+=f'#define ALGOL_HADES_BANK {z}\n'
    (OUT/'cine.bin').write_bytes(data)
    (OUT/'algol.h').write_text(header)
    cfg=json.loads((P/'.mddev/project.json').read_text())
    cfg['region_target']=['NTSC']
    cfg['toolchain'].update(defines={'MOF_ALGOL_PILOT':1},include_dirs=[str(OUT.relative_to(P))],
         makesms_extra=['-pp','-mbank',str(OUT.relative_to(P)/'cine.bin')+f':0:{len(data)//BANK}:2'])
    (OUT/'build.json').write_text(json.dumps(cfg,indent=2)+'\n')
    report=dict(sources=hashes,peak_line=max(peaks),peak_sat=max(v[1] for v in peaks),
                shots=clips,times=starts,errors=[v[-1] for v in parts+hs],
                pages=len(data)//BANK,bytes_vram=656,bytes_sat=76,colors=16,
                sha256=sha256(data).hexdigest())
    (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Line/SAT',report['peak_line'],report['peak_sat'],'pages',report['pages'])

if __name__=='__main__':pack()
